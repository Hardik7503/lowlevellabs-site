# Shorts topic backlog

The daily task takes the first 10 topics that are not yet in `posted.json`, working top to bottom.
Add new topics anywhere (hot ones near the top). One line per topic: `slug | angle / hook`.

## C for embedded
- const-vs-volatile-vs-static | the three keywords and what each really changes
- static-keyword-3-meanings | file scope, function scope, internal linkage
- bit-manipulation-tricks | set, clear, toggle, test a bit — and the macro trap
- struct-padding | why sizeof(struct) is bigger than you think; packed and its cost
- endianness | little vs big endian, and where it bites (network, CAN, files)
- integer-promotion-bug | uint8_t math that silently goes wrong
- function-pointers-callbacks | callbacks and jump tables in firmware
- pointer-to-register | how `*(volatile uint32_t*)0x40020014` works
- undefined-behavior-firmware | 3 UB bugs the optimizer will exploit
- inline-vs-macro | why `#define MAX(a,b)` can increment twice
- fixed-point-math | Q15 / Q31 when you have no FPU
- restrict-keyword | the hint that unlocks faster loops
- memcpy-alignment | unaligned access faults on Cortex-M0
- circular-buffer | ring buffer for UART RX, with head/tail diagram
- state-machine-in-c | switch-based vs table-driven FSM

## Microcontroller internals
- dma-explained | moving data without the CPU (see specs/example-dma.json)
- memory-map-cortex-m | flash, SRAM, peripherals, PPB on one map
- nvic-priorities | preemption vs sub-priority, lower number wins
- systick-timer | the 24-bit down counter behind every HAL_Delay
- clock-tree-pll | HSI, HSE, PLL → SYSCLK, AHB, APB
- gpio-modes | push-pull vs open-drain vs pull-up, with circuit block diagram
- watchdog-timer | IWDG vs WWDG, and how not to kick it blindly
- low-power-modes | sleep, stop, standby — what keeps running
- linker-script-basics | MEMORY and SECTIONS in 60 seconds
- flash-vs-eeprom | erase granularity and wear
- hardfault-debugging | reading the stacked PC to find the crash
- bootloader-basics | how a bootloader jumps to the app
- bit-banding | atomic single-bit writes on Cortex-M3/M4
- memory-barriers-dmb-dsb-isb | when the CPU reorders your writes
- cache-coherency-dma | clean vs invalidate on Cortex-M7

## Communication protocols
- uart-explained | start bit, data, parity, stop — with timing diagram
- spi-explained | MOSI, MISO, SCK, CS and the 4 modes
- i2c-explained | open drain, ACK/NACK, 7-bit address
- i2c-vs-spi | which to pick and why
- can-bus-basics | differential pair, arbitration by ID
- can-arbitration | why lower ID wins, bit by bit
- usb-basics | host, device, endpoints, enumeration
- rs485-vs-rs232 | voltage levels, distance, multi-drop
- baud-rate-mismatch | why a 3% clock error garbles UART
- i2c-pullup-resistors | how to size them, rise time
- spi-modes-cpol-cpha | the four modes in one diagram
- ethernet-mii-rmii | MAC, PHY and the interface between them
- modbus-rtu | frames, function codes, CRC

## RTOS
- rtos-vs-superloop | when a while(1) stops being enough
- task-states | ready, running, blocked, suspended
- context-switch | what gets saved, PendSV on Cortex-M
- priority-inversion | low holds, high waits, medium wins
- deadlock | the four conditions and lock ordering
- queue-vs-semaphore | passing data vs signalling
- task-notification | FreeRTOS's fastest signal
- stack-overflow-rtos | sizing stacks and canaries
- tickless-idle | saving power in an RTOS
- reentrancy | why strtok breaks in a multitasking system
- critical-section | disabling interrupts vs scheduler lock
- rate-monotonic | assigning priorities by period

## Embedded Linux
- device-tree-basics | describing hardware to the kernel
- kernel-vs-user-space | why drivers live in the kernel
- character-driver | open, read, write, ioctl in 60s
- boot-flow-embedded-linux | ROM → SPL → U-Boot → kernel → init
- mmio-in-linux | ioremap and readl/writel
- interrupt-top-bottom-half | why the work is split
- preempt-rt | what the real-time patch changes
- mmu-vs-mpu | virtual memory vs protection only
- sysfs-gpio | controlling GPIO from userspace
- yocto-vs-buildroot | choosing a build system

## Hardware basics for firmware engineers
- pull-up-resistor | why a floating pin reads random values
- debouncing | switch bounce and two ways to fix it
- adc-basics | resolution, sampling, reference voltage
- pwm-explained | duty cycle, frequency, dimming an LED
- oscilloscope-vs-logic-analyzer | which tool for which bug
- jtag-vs-swd | pins, speed, what each gives you
- decoupling-capacitors | why every chip has a 100nF cap
- level-shifting | 3.3 V meets 5 V
- brown-out-reset | what happens when the supply sags

## Interview favourites
- interview-volatile | the 3 cases interviewers want to hear
- interview-isr-return-value | why an ISR can't return a value or take arguments
- interview-reverse-bits | reverse bits in a byte, fast
- interview-count-set-bits | popcount three ways
- interview-endianness-check | detect endianness in 2 lines
- interview-malloc-embedded | why many teams ban malloc
- interview-stack-vs-heap | where each variable lives
- interview-memory-sections | text, data, bss, heap, stack in one diagram
- interview-mutex-in-isr | why you can't take a mutex in an ISR
- interview-big-o-firmware | when O(n) beats O(1) on a microcontroller
