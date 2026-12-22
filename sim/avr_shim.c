/* Runs the compiled Uno firmware in simavr for the Python tests: real instruction timing,
   Timer1, UART, pins and watchdog. */
#include <simavr/avr_ioport.h>
#include <simavr/avr_timer.h>
#include <simavr/avr_uart.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>
#include <stdlib.h>
#include <string.h>

#define F_CPU_HZ 16000000UL
#define BYTE_CYCLES 1400 /* one character at 115200 baud, rounded up */
#define DDRB_ADDR 0x24
#define TCCR1A_ADDR 0x80
#define DDRD_ADDR 0x2A
#define PORTD_ADDR 0x2B
#define PORTB_ADDR 0x25

typedef struct {
  avr_t* avr;
  avr_irq_t* uart_in;
  avr_irq_t* estop_pin;
  int estop_pressed;
  char tx[4096];
  int tx_len;
  unsigned char rx[1024];
  int rx_head, rx_tail;
  avr_cycle_count_t rx_next;
  long net_steps;     /* since last read, driver enabled */
  long total_pulses;  /* every step pulse, enabled or not */
  avr_cycle_count_t last_pulse, min_period;
} sim_t;

int sim_enabled(sim_t* s) {
  /* EN is active low; while the pin is an input the external pull-up holds it off. */
  return (s->avr->data[DDRD_ADDR] & 0x80) && !(s->avr->data[PORTD_ADDR] & 0x80);
}

static void on_tx(avr_irq_t* irq, uint32_t value, void* param) {
  sim_t* s = param;
  (void)irq;
  if (s->tx_len < (int)sizeof s->tx) s->tx[s->tx_len++] = (char)value;
}

/* A step is a Timer1 compare match that drives D9 (OC1A) high. Watching the pin's level
   instead would miss about one step in 4000: the library ends each pulse with the timer's
   force-compare bit, simavr 1.6 doesn't implement that bit, and what ends the pulse in its
   place is skipped when the compare value is 65535, so two pulses merge into one. */
static void on_compare_a(avr_irq_t* irq, uint32_t value, void* param) {
  sim_t* s = param;
  (void)irq;
  int set_on_match = (s->avr->data[TCCR1A_ADDR] & 0xC0) == 0xC0;
  int is_output = s->avr->data[DDRB_ADDR] & 0x02;
  if (!(value & 1) || !set_on_match || !is_output) return;
  avr_cycle_count_t now = s->avr->cycle;
  if (s->total_pulses && now - s->last_pulse < s->min_period) s->min_period = now - s->last_pulse;
  s->last_pulse = now;
  s->total_pulses++;
  if (sim_enabled(s)) s->net_steps += (s->avr->data[PORTB_ADDR] & 1) ? 1 : -1;
}

/* The contact sets the pin's level until told otherwise. Raising the pin alone isn't enough:
   simavr puts the pull-up's level back whenever the firmware writes to the port. */
void sim_estop(sim_t* s, int pressed) {
  s->estop_pressed = pressed;
  avr_ioport_external_t level = {.name = 'D', .mask = 1 << 2, .value = pressed ? 0 : 1 << 2};
  avr_ioctl(s->avr, AVR_IOCTL_IOPORT_SET_EXTERNAL('D'), &level);
  avr_raise_irq(s->estop_pin, pressed ? 0 : 1);
}

sim_t* sim_new(const char* elf) {
  elf_firmware_t fw;
  memset(&fw, 0, sizeof fw);
  if (elf_read_firmware(elf, &fw)) return NULL;
  sim_t* s = calloc(1, sizeof *s);
  s->min_period = (avr_cycle_count_t)-1;
  s->avr = avr_make_mcu_by_name("atmega328p");
  avr_init(s->avr);
  s->avr->log = LOG_ERROR;
  avr_load_firmware(s->avr, &fw);
  s->avr->frequency = F_CPU_HZ;
  uint32_t flags = 0;
  avr_ioctl(s->avr, AVR_IOCTL_UART_GET_FLAGS('0'), &flags);
  flags &= ~AVR_UART_FLAG_STDIO;
  avr_ioctl(s->avr, AVR_IOCTL_UART_SET_FLAGS('0'), &flags);
  s->uart_in = avr_io_getirq(s->avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_INPUT);
  avr_irq_register_notify(avr_io_getirq(s->avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_OUTPUT), on_tx, s);
  avr_irq_register_notify(avr_io_getirq(s->avr, AVR_IOCTL_TIMER_GETIRQ('1'), TIMER_IRQ_OUT_COMP), on_compare_a, s);
  s->estop_pin = avr_io_getirq(s->avr, AVR_IOCTL_IOPORT_GETIRQ('D'), 2);
  sim_estop(s, 0);
  return s;
}

void sim_free(sim_t* s) {
  avr_terminate(s->avr);
  free(s);
}


void sim_send(sim_t* s, const char* data, int n) {
  for (int i = 0; i < n; i++) {
    s->rx[s->rx_head] = (unsigned char)data[i];
    s->rx_head = (s->rx_head + 1) % (int)sizeof s->rx;
  }
}

/* Returns 0, or -1 if the processor stopped or crashed. */
int sim_run_us(sim_t* s, long us) {
  avr_cycle_count_t end = s->avr->cycle + (avr_cycle_count_t)us * 16;
  while (s->avr->cycle < end) {
    if (s->rx_head != s->rx_tail && s->avr->cycle >= s->rx_next) {
      avr_raise_irq(s->uart_in, s->rx[s->rx_tail]);
      s->rx_tail = (s->rx_tail + 1) % (int)sizeof s->rx;
      s->rx_next = s->avr->cycle + BYTE_CYCLES;
    }
    int state = avr_run(s->avr);
    if (state == cpu_Done || state == cpu_Crashed) return -1;
    if (s->avr->pc == 0) {
      /* Reset. simavr zeroes the pin's input register; the real contact and pull-up keep
         their level. Repeated levels are ignored, so go through the other one. */
      avr_raise_irq(s->estop_pin, s->estop_pressed);
      sim_estop(s, s->estop_pressed);
    }
  }
  return 0;
}

int sim_read(sim_t* s, char* out, int max) {
  int n = s->tx_len < max ? s->tx_len : max;
  memcpy(out, s->tx, n);
  s->tx_len = 0;
  return n;
}

long sim_take_steps(sim_t* s) {
  long n = s->net_steps;
  s->net_steps = 0;
  return n;
}
long sim_total_pulses(sim_t* s) { return s->total_pulses; }
long sim_min_period_us(sim_t* s) { return (long)(s->min_period / 16); }
