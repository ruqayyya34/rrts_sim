#!/usr/bin/env python3

import tkinter as tk

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class ArrowTeleop(Node):

    def __init__(self):
        super().__init__('rrts_arrow_teleop')

        self.publisher = self.create_publisher(
            Twist, '/model/rrts/cmd_vel', 10
        )

        self.linear_speed = 0.8
        self.angular_speed = 0.8
        self.active_keys = set()

        self.root = tk.Tk()
        self.root.title('RRTS - Arrow Key Control')
        self.root.geometry('380x320')
        self.root.resizable(False, False)

        tk.Label(
            self.root,
            text='RRTS Robot Control',
            font=('Arial', 16, 'bold')
        ).pack(pady=12)

        self.status = tk.Label(
            self.root,
            text='Robot stopped',
            font=('Arial', 12)
        )
        self.status.pack(pady=5)

        self.create_buttons()

        tk.Label(
            self.root,
            text='Use arrow keys. Release to stop.',
            font=('Arial', 10)
        ).pack(pady=10)

        self.root.bind('<KeyPress>', self.on_key_press)
        self.root.bind('<KeyRelease>', self.on_key_release)
        self.root.bind('<FocusOut>', self.on_focus_out)

        self.root.protocol(
            'WM_DELETE_WINDOW', self.close_window
        )

        self.timer = self.create_timer(
            0.05, self.publish_velocity
        )

        self.root.after(100, self.root.focus_force)

    def create_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=10)

        buttons = [
            ('↑', 0, 1, 'Up'),
            ('←', 1, 0, 'Left'),
            ('■ STOP', 1, 1, 'STOP'),
            ('→', 1, 2, 'Right'),
            ('↓', 2, 1, 'Down'),
        ]

        for text, row, col, direction in buttons:
            tk.Button(
                frame,
                text=text,
                width=8,
                command=lambda d=direction: self.move_once(d)
            ).grid(row=row, column=col, padx=4, pady=4)

    def on_key_press(self, event):
        if event.keysym in ('Up', 'Down', 'Left', 'Right'):
            self.active_keys.add(event.keysym)

    def on_key_release(self, event):
        self.active_keys.discard(event.keysym)

    def on_focus_out(self, event):
        self.active_keys.clear()
        self.publish_stop()

    def move_once(self, direction):
        if direction == 'STOP':
            self.stop_robot()
            return

        self.active_keys.clear()
        self.active_keys.add(direction)
        self.publish_velocity()
        self.active_keys.clear()
        self.publish_stop()

    def publish_velocity(self):
        msg = Twist()

        if 'Up' in self.active_keys:
            msg.linear.x = self.linear_speed
        elif 'Down' in self.active_keys:
            msg.linear.x = -self.linear_speed

        if 'Left' in self.active_keys:
            msg.angular.z = self.angular_speed
        elif 'Right' in self.active_keys:
            msg.angular.z = -self.angular_speed

        self.publisher.publish(msg)

        if self.active_keys:
            self.status.config(text='Robot moving')
        else:
            self.status.config(text='Robot stopped')

    def publish_stop(self):
        self.publisher.publish(Twist())

    def stop_robot(self):
        self.active_keys.clear()
        self.publish_stop()
        self.status.config(text='Robot stopped')

    def close_window(self):
        self.stop_robot()
        self.root.destroy()

    def spin_ros(self):
        rclpy.spin_once(self, timeout_sec=0)
        self.root.after(50, self.spin_ros)

    def run(self):
        try:
            self.root.after(50, self.spin_ros)
            self.root.mainloop()
        finally:
            self.stop_robot()
            self.destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ArrowTeleop()

    try:
        node.run()
    finally:
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()





    