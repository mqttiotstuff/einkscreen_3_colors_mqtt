# Documentation

A 4.2" black, white and red e-paper screen, driven by an ESP32-S3 over MQTT, with four touch buttons.

![The finished device](support/images/assembly.png)

**To build it**, follow the [build notice](build.md). It links to the other pages when you need them.

| Page | Content |
| --- | --- |
| [Parts](parts.md) | Everything to buy, what each part does, what to check on arrival |
| [Build notice](build.md) | Printing, soldering, installation, tests, assembly, faults, care |
| [Wiring](wiring.md) | Connections of the screen, the touch buttons and the power, and the checks to make |
| [3D-printed case](support/README.md) | Overview, values to measure, printing, OpenSCAD commands |
| [Printed elements](support/elements.md) | Each detail of the case: purpose, dimensions, setting |
| [MicroPython and the screen](micropython.md) | Installing MicroPython and the program, testing the screen, how the screen is driven |
| [MQTT commands](mqtt.md) | The protocol: how a program draws on the screen, in black, white and red |
| [Implementation](implementation.md) | The MicroPython program: how it works, refresh rules, connection, tests, how to add a command |
| [Functions](../FUNCTIONS.md) | What the device does, what is still to write, open decisions |
| [Project README](../README.md) | Presentation, hardware, limits, project layout |

The documents of the manufacturers are in [`datasheets/`](../datasheets/). An earlier case, for other parts, is described in [`case/`](../case/README.md). Do not print it for this device.
