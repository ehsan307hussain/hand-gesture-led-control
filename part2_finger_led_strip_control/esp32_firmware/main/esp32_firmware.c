#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/uart.h"
#include "esp_err.h"
#include "led_strip.h"

#define LED_GPIO     18
#define TOTAL_LEDS   36
#define START_LED    4
#define END_LED      15
#define ACTIVE_LEDS  (END_LED - START_LED + 1)

#define BRIGHTNESS   45
#define UART_PORT    UART_NUM_0
#define BAUD_RATE    115200

static led_strip_handle_t strip;

// Initialize LED strip
void init_led_strip(void)
{
    led_strip_config_t strip_config = {
        .strip_gpio_num = LED_GPIO,
        .max_leds = TOTAL_LEDS,
        .led_model = LED_MODEL_WS2812,
        .color_component_format =
            LED_STRIP_COLOR_COMPONENT_FMT_GRB,
    };

    led_strip_rmt_config_t rmt_config = {
        .resolution_hz = 10 * 1000 * 1000,
        .flags.with_dma = false,
    };

    ESP_ERROR_CHECK(
        led_strip_new_rmt_device(
            &strip_config,
            &rmt_config,
            &strip
        )
    );

    led_strip_clear(strip);
}

// Initialize UART communication
void init_uart(void)
{
    uart_config_t uart_config = {
        .baud_rate = BAUD_RATE,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };

    ESP_ERROR_CHECK(
        uart_param_config(UART_PORT, &uart_config)
    );

    ESP_ERROR_CHECK(
        uart_driver_install(
            UART_PORT, 1024, 0, 0, NULL, 0
        )
    );
}

// Update physical LEDs
void update_leds(int count)
{
    if (count < 0)
        count = 0;

    if (count > ACTIVE_LEDS)
        count = ACTIVE_LEDS;

    for (int i = 0; i < TOTAL_LEDS; i++)
    {
        if (i >= START_LED &&
            i < START_LED + count)
        {
            led_strip_set_pixel(
                strip, i, 0, BRIGHTNESS, 0
            );
        }
        else
        {
            led_strip_set_pixel(
                strip, i, 0, 0, 0
            );
        }
    }

    led_strip_refresh(strip);
}

// Main function
void app_main(void)
{
    init_led_strip();
    init_uart();

    char buffer[16];
    int index = 0;
    uint8_t data;

    while (1)
    {
        int len = uart_read_bytes(
            UART_PORT,
            &data,
            1,
            pdMS_TO_TICKS(100)
        );

        if (len > 0)
        {
            if (data == '\n')
            {
                buffer[index] = '\0';

                if (index > 0)
                {
                    int count = atoi(buffer);
                    update_leds(count);
                }

                index = 0;
            }
            else if (data >= '0' && data <= '9')
            {
                if (index < sizeof(buffer) - 1)
                {
                    buffer[index++] = data;
                }
            }
        }
    }
}