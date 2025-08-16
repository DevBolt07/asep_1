import cv2
import os
import requests
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

class TrafficAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚦 Traffic Image Analyzer")
        self.root.geometry("1200x900")
        self.root.configure(bg='#f8f9fa')
        self.root.state('zoomed')  # Start maximized on Windows
        
        # Configure modern styles
        self.setup_styles()
        self.create_widgets()
        
        self.output_image = None
        self.image_path = None
        self.green_signal_time = 0

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 20, 'bold'), 
                       background='#f8f9fa', 
                       foreground='#2c3e50')
        
        style.configure('Subtitle.TLabel', 
                       font=('Segoe UI', 11), 
                       background='#f8f9fa', 
                       foreground='#7f8c8d')
        
        style.configure('Heading.TLabel', 
                       font=('Segoe UI', 12, 'bold'), 
                       background='#f8f9fa', 
                       foreground='#34495e')
        
        style.configure('Info.TLabel', 
                       font=('Segoe UI', 11), 
                       background='#f8f9fa', 
                       foreground='#5d6d7e')
        
        style.configure('Success.TLabel', 
                       font=('Segoe UI', 12, 'bold'), 
                       background='#f8f9fa', 
                       foreground='#27ae60')
        
        style.configure('Countdown.TLabel', 
                       font=('Segoe UI', 28, 'bold'), 
                       background='#f8f9fa', 
                       foreground='#e74c3c')
        
        style.configure('Custom.TButton', 
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 10))
        
        style.configure('Emergency.TButton', 
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 10))
        
        # Configure colors for buttons
        style.map('Emergency.TButton',
                 background=[('active', '#c0392b'), ('!active', '#e74c3c')],
                 foreground=[('active', 'white'), ('!active', 'white')])

    def create_widgets(self):
        # Main container
        main_container = tk.Frame(self.root, bg='#f8f9fa')
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Header section
        header_frame = tk.Frame(main_container, bg='#f8f9fa', height=80)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        title_label = ttk.Label(header_frame, text="🚦 Traffic Image Analyzer", style='Title.TLabel')
        title_label.pack(pady=(10, 5))
        
        subtitle_label = ttk.Label(header_frame, text="AI-Powered Traffic Density Analysis & Signal Management", 
                                  style='Subtitle.TLabel')
        subtitle_label.pack()
        
        # Create main content area with two columns
        content_frame = tk.Frame(main_container, bg='#f8f9fa')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left column - Image and Upload
        left_column = tk.Frame(content_frame, bg='#f8f9fa')
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Upload section
        upload_frame = ttk.LabelFrame(left_column, text="  📁 Image Upload  ", padding=15)
        upload_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.upload_button = ttk.Button(upload_frame, text="📂 Choose Traffic Image", 
                                       command=self.load_image, style='Custom.TButton')
        self.upload_button.pack()
        
        # Large Image display section
        image_frame = ttk.LabelFrame(left_column, text="  🖼️ Image Analysis  ", padding=15)
        image_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a large canvas for image display
        self.image_canvas = tk.Canvas(image_frame, bg='white', relief=tk.SUNKEN, bd=2, height=500)
        self.image_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Default text on canvas
        self.canvas_text = self.image_canvas.create_text(
            400, 250, 
            text="📷\n\nNo Image Selected\n\nClick 'Choose Traffic Image' to upload an image for analysis",
            font=('Segoe UI', 14), 
            fill='#95a5a6',
            justify=tk.CENTER
        )
        
        # Right column - Results and Controls
        right_column = tk.Frame(content_frame, bg='#f8f9fa', width=400)
        right_column.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_column.pack_propagate(False)
        
        # Results section
        results_frame = ttk.LabelFrame(right_column, text="  📊 Analysis Results  ", padding=20)
        results_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.result_label = ttk.Label(results_frame, 
                                     text="No analysis performed yet.\nUpload an image to begin.", 
                                     style='Info.TLabel', justify=tk.CENTER)
        self.result_label.pack(pady=10)
        
        # Action buttons section
        action_frame = ttk.LabelFrame(right_column, text="  ⚡ Actions  ", padding=20)
        action_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.start_button = ttk.Button(action_frame, text="✅ Approve & Start Timer", 
                                      command=self.start_countdown, style='Custom.TButton')
        self.start_button.pack(fill=tk.X, pady=(0, 10))
        self.start_button.pack_forget()
        
        self.emergency_button = ttk.Button(action_frame, text="🚨 Emergency Override", 
                                          command=self.handle_emergency, style='Emergency.TButton')
        self.emergency_button.pack(fill=tk.X)
        self.emergency_button.pack_forget()
        
        # Countdown section
        countdown_frame = ttk.LabelFrame(right_column, text="  ⏱️ Traffic Light Timer  ", padding=20)
        countdown_frame.pack(fill=tk.BOTH, expand=True)
        
        self.countdown_label = ttk.Label(countdown_frame, text="", style='Countdown.TLabel')
        self.countdown_label.pack(pady=(20, 15))
        
        # Progress bar
        self.progress = ttk.Progressbar(countdown_frame, mode='determinate', length=300)
        self.progress.pack(fill=tk.X, pady=(0, 15))
        self.progress.pack_forget()
        
        # Status label
        self.status_label = ttk.Label(countdown_frame, text="", style='Info.TLabel', justify=tk.CENTER)
        self.status_label.pack()
        
        # Bottom info section
        info_frame = tk.Frame(right_column, bg='#ecf0f1', relief=tk.RAISED, bd=1)
        info_frame.pack(fill=tk.X, pady=(15, 0))
        
        info_text = tk.Label(info_frame, 
                           text="💡 Tips:\n• Use clear traffic images\n• Ensure good lighting\n• Multiple vehicles work best",
                           font=('Segoe UI', 9), bg='#ecf0f1', fg='#34495e', justify=tk.LEFT)
        info_text.pack(pady=10, padx=10)

    def load_image(self):
        self.image_path = filedialog.askopenfilename(
            title="Select Traffic Image for Analysis",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )
        if self.image_path:
            self.process_image(self.image_path)

    def process_image(self, image_path):
        # Show processing status
        self.result_label.config(text="🔄 Processing image...\nPlease wait...")
        self.root.update()
        
        try:
            image = cv2.imread(image_path)
            if image is None:
                messagebox.showerror("Error", "Unable to load the selected image!\nPlease choose a valid image file.")
                return

            vehicle_count, annotated_image = self.detect_vehicles(image)
            self.green_signal_time = self.get_green_signal_time(vehicle_count)

            self.output_image = Image.fromarray(annotated_image)
            
            # Update results
            result_text = f"✅ Analysis Complete!\n\n🚗 Vehicles Detected: {vehicle_count}\n⏱️ Green Time: {self.green_signal_time}s\n\n📈 Traffic Density: {'High' if vehicle_count > 5 else 'Medium' if vehicle_count > 2 else 'Low'}"
            self.result_label.config(text=result_text, style='Success.TLabel')
            
            self.display_output_image()
            
        except Exception as e:
            messagebox.showerror("Processing Error", f"An error occurred:\n{str(e)}")

    def detect_vehicles(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        vehicle_count = 0
        for contour in contours:
            if cv2.contourArea(contour) > 500:
                vehicle_count += 1
                x, y, w, h = cv2.boundingRect(contour)
                
                # Draw bounding box
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 3)
                
                # Draw center point
                center_x, center_y = x + w // 2, y + h // 2
                cv2.circle(image, (center_x, center_y), 8, (0, 0, 255), -1)
                
                # Add vehicle label with background
                label = f"V{vehicle_count}"
                font_scale = 0.8
                thickness = 2
                (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
                
                # Background rectangle for text
                cv2.rectangle(image, (x, y - text_height - 15), (x + text_width + 10, y - 5), (0, 255, 0), -1)
                cv2.putText(image, label, (x + 5, y - 10), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness)

        return vehicle_count, cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    def get_green_signal_time(self, vehicle_count):
        try:
            response = requests.post('http://localhost:5000/process', 
                                   json={'vehicle_count': vehicle_count}, timeout=10)
            if response.status_code == 200:
                return response.json().get('green_signal_time', 30)
            else:
                raise Exception("Server error")
        except Exception as e:
            fallback_time = min(max(vehicle_count * 3, 15), 60)
            messagebox.showwarning("Server Unavailable", 
                                 f"Using fallback calculation: {fallback_time} seconds")
            return fallback_time

    def display_output_image(self):
        if self.output_image:
            # Clear canvas
            self.image_canvas.delete("all")
            
            # Get canvas dimensions
            canvas_width = self.image_canvas.winfo_width()
            canvas_height = self.image_canvas.winfo_height()
            
            # Handle case where canvas hasn't been drawn yet
            if canvas_width <= 1:
                canvas_width = 700
                canvas_height = 500
            
            # Resize image to fit canvas while maintaining aspect ratio
            img_copy = self.output_image.copy()
            img_width, img_height = img_copy.size
            
            # Calculate scaling factor
            scale_w = (canvas_width - 20) / img_width
            scale_h = (canvas_height - 20) / img_height
            scale = min(scale_w, scale_h)
            
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            
            img_copy = img_copy.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage and display
            self.photo = ImageTk.PhotoImage(img_copy)
            
            # Center the image on canvas
            x = (canvas_width - new_width) // 2
            y = (canvas_height - new_height) // 2
            
            self.image_canvas.create_image(x, y, anchor=tk.NW, image=self.photo)
            
            # Show action buttons
            self.start_button.pack(fill=tk.X, pady=(0, 10))
            self.emergency_button.pack(fill=tk.X)

    def handle_emergency(self):
        self.green_signal_time = 40
        emergency_text = f"🚨 EMERGENCY OVERRIDE!\n\n⚠️ Priority vehicle detected\n⏱️ Extended time: {self.green_signal_time}s\n\n🚑 Emergency protocols active"
        self.result_label.config(text=emergency_text, foreground='#e74c3c')
        messagebox.showinfo("Emergency Mode", "Emergency vehicle priority activated!")
        self.start_countdown()

    def start_countdown(self):
        # Hide action buttons
        self.start_button.pack_forget()
        self.emergency_button.pack_forget()
        
        # Show progress bar
        self.progress.pack(fill=tk.X, pady=(0, 15))
        self.progress['maximum'] = self.green_signal_time
        
        # Start countdown
        self.run_countdown(self.green_signal_time)

    def run_countdown(self, time_left):
        if time_left >= 0:
            # Update countdown display
            self.countdown_label.config(text=f"{time_left}")
            
            # Update progress bar
            progress_value = self.green_signal_time - time_left
            self.progress['value'] = progress_value
            
            # Update status with color coding
            if time_left > 10:
                self.status_label.config(text="🟢 GREEN LIGHT\nVehicles may proceed", foreground='#27ae60')
            elif time_left > 5:
                self.status_label.config(text="🟡 PREPARE TO STOP\nLight changing soon", foreground='#f39c12')
            elif time_left > 0:
                self.status_label.config(text="🔴 GET READY TO STOP\nRed light coming", foreground='#e74c3c')
            else:
                self.status_label.config(text="🛑 RED LIGHT\nSTOP", foreground='#c0392b')
            
            # Schedule next update
            self.root.after(1000, self.run_countdown, time_left - 1)
        else:
            # Countdown finished
            self.countdown_label.config(text="STOP", foreground='#c0392b')
            self.progress['value'] = self.progress['maximum']
            self.status_label.config(text="🛑 TRAFFIC STOPPED\nCycle complete", foreground='#c0392b')
            
            # Wait then prompt for new image
            self.root.after(3000, self.prompt_new_image)

    def prompt_new_image(self):
        response = messagebox.askyesno("New Analysis", 
                                     "Traffic light cycle complete!\n\nAnalyze another image?")
        if response:
            self.reset_interface()
            self.load_image()
        else:
            self.root.quit()

    def reset_interface(self):
        """Reset the interface for new analysis"""
        # Clear canvas
        self.image_canvas.delete("all")
        self.canvas_text = self.image_canvas.create_text(
            400, 250, 
            text="📷\n\nNo Image Selected\n\nClick 'Choose Traffic Image' to upload an image for analysis",
            font=('Segoe UI', 14), 
            fill='#95a5a6',
            justify=tk.CENTER
        )
        
        # Reset labels
        self.result_label.config(text="No analysis performed yet.\nUpload an image to begin.", style='Info.TLabel')
        self.countdown_label.config(text="", foreground='#e74c3c')
        self.status_label.config(text="", foreground='#5d6d7e')
        
        # Hide elements
        self.progress.pack_forget()
        self.start_button.pack_forget()
        self.emergency_button.pack_forget()
        
        # Reset variables
        self.output_image = None
        self.image_path = None
        self.green_signal_time = 0

if __name__ == '__main__':
    root = tk.Tk()
    app = TrafficAnalyzerApp(root)
    root.mainloop()