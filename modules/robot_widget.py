"""
Robot Mascot Widget
A programmatic robot character drawn using Canvas that can animate
"""
import customtkinter as ctk
import math
import time

class RobotWidget(ctk.CTkFrame):
    def __init__(self, master, width=150, height=150, **kwargs):
        super().__init__(master, width=width, height=height, fg_color="transparent", **kwargs)
        
        self.width = width
        self.height = height
        
        # Create canvas
        self.canvas = ctk.CTkCanvas(
            self, 
            width=width, 
            height=height, 
            bg="#1a1a2e",  # Match background
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Robot colors
        self.colors = {
            "body": "#4361ee",
            "screen": "#1a1a1a",
            "eyes": "#00f5d4",
            "light": "#ff006e",
            "metal": "#e0e0e0"
        }
        
        # Animation state
        self.is_animating = False
        self.eye_state = "open"  # open, closed
        self.hover_offset = 0
        self.hover_dir = 1
        
        # Draw initial state
        self.draw_robot()
        
        # Start animation
        self.start_animation()
        
    def draw_robot(self):
        """Draw the robot on canvas"""
        self.canvas.delete("all")
        
        cx, cy = self.width / 2, self.height / 2
        
        # Floating offset
        y_off = self.hover_offset
        
        # Antenna
        self.canvas.create_line(cx, cy-50+y_off, cx, cy-70+y_off, fill=self.colors["metal"], width=3)
        self.canvas.create_oval(cx-4, cy-74+y_off, cx+4, cy-66+y_off, fill=self.colors["light"], outline="")
        
        # Head/Body (Rounded square-ish)
        # Using a polygon/oval combination for a cute shape
        self.canvas.create_oval(cx-40, cy-50+y_off, cx+40, cy+40+y_off, fill=self.colors["body"], outline="")
        
        # Screen/Face area
        self.canvas.create_oval(cx-30, cy-35+y_off, cx+30, cy+15+y_off, fill=self.colors["screen"], outline="")
        
        # Eyes
        if self.eye_state == "open":
            # Left Eye
            self.canvas.create_oval(cx-18, cy-15+y_off, cx-8, cy-5+y_off, fill=self.colors["eyes"], outline="")
            # Right Eye
            self.canvas.create_oval(cx+8, cy-15+y_off, cx+18, cy-5+y_off, fill=self.colors["eyes"], outline="")
        else:
            # Blink (Lines)
            self.canvas.create_line(cx-18, cy-10+y_off, cx-8, cy-10+y_off, fill=self.colors["eyes"], width=2)
            self.canvas.create_line(cx+8, cy-10+y_off, cx+18, cy-10+y_off, fill=self.colors["eyes"], width=2)
            
        # Smile (small arc)
        self.canvas.create_arc(cx-10, cy-5+y_off, cx+10, cy+10+y_off, start=0, extent=-180, style="arc", outline=self.colors["eyes"], width=2)
        
        # Arms
        self.canvas.create_oval(cx-50, cy-10+y_off, cx-35, cy+10+y_off, fill=self.colors["body"], outline="")
        self.canvas.create_oval(cx+35, cy-10+y_off, cx+50, cy+10+y_off, fill=self.colors["body"], outline="")
        
    def start_animation(self):
        """Start the animation loop"""
        self.is_animating = True
        self.animate_hover()
        self.animate_blink()
        
    def animate_hover(self):
        """Hover up and down"""
        if not self.is_animating:
            return
            
        # Update offset
        self.hover_offset += 0.5 * self.hover_dir
        if abs(self.hover_offset) > 5:
            self.hover_dir *= -1
            
        self.draw_robot()
        
        # Schedule next frame (approx 30 FPS)
        self.after(33, self.animate_hover)
        
    def animate_blink(self):
        """Random blinking"""
        if not self.is_animating:
            return
            
        # Close eyes
        self.eye_state = "closed"
        
        # Open after 200ms
        self.after(200, lambda: setattr(self, 'eye_state', 'open'))
        
        # Schedule next blink (random 2-5 seconds)
        import random
        next_blink = random.randint(2000, 5000)
        self.after(next_blink, self.animate_blink)
        
    def destroy(self):
        self.is_animating = False
        super().destroy()
