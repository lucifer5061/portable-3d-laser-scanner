# Gazebo Models

The thesis simulation used a custom `my_lab` model, an `office_chair`, a `visitor_chair`, and the scanner itself. Those mesh assets are not redistributed here.

## What is included

- `../urdf/scanner.urdf.xacro` — the scanner is spawned from URDF, not a model directory.
- `../worlds/gz_world.sdf` — a single-file world that builds the room and two simple test objects from primitives, so the simulation runs without external meshes.

## Adding the original assets

A Gazebo model is a directory containing `model.config` and `model.sdf` (plus meshes):

```
models/
└── my_lab/
    ├── model.config
    ├── model.sdf
    └── meshes/
        └── lab.dae
```

`model.config`:

```xml
<?xml version="1.0"?>
<model>
  <name>my_lab</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <author>
    <name>FYDP Group 06</name>
    <email>syedahmed.zulfiqar@gmail.com</email>
  </author>
  <description>Autonomous Systems Lab environment</description>
</model>
```

`model.sdf` should reference the mesh:

```xml
<?xml version="1.0"?>
<sdf version="1.9">
  <model name="my_lab">
    <static>true</static>
    <link name="lab">
      <collision name="collision">
        <geometry><mesh><uri>model://my_lab/meshes/lab.dae</uri></mesh></geometry>
      </collision>
      <visual name="visual">
        <geometry><mesh><uri>model://my_lab/meshes/lab.dae</uri></mesh></geometry>
      </visual>
    </link>
  </model>
</sdf>
```

## Resource path

`simulation.launch.py` prepends this directory to `GZ_SIM_RESOURCE_PATH`. You can also export it manually:

```bash
export GZ_SIM_RESOURCE_PATH=$PWD/ros2_ws/src/portable_laser_scanner/models:$GZ_SIM_RESOURCE_PATH
```

## Test objects

The included world uses simple primitive stand-ins at the thesis positions:

| Object | X | Y | Z | Yaw |
|---|---|---|---|---|
| Office chair | 0.789 | 3.754 | 0.100 | 2.940 |
| Visitor chair | 0.615 | −2.390 | 0.100 | −2.927 |

Replace them with detailed chair models if you need a closer visual match to the thesis renders.
