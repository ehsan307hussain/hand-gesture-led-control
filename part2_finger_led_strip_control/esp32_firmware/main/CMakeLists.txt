idf_component_register(
    SRCS "esp32_firmware.c"
    INCLUDE_DIRS "."
    PRIV_REQUIRES esp_driver_uart
)