import os
import sys
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

class ImageCompressor:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Image Compressor")
        self.root.geometry("600x500")
        
        self.input_path = ""
        self.output_path = ""
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Input file selection
        ttk.Label(main_frame, text="Select Image:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_label = ttk.Label(main_frame, text="No file selected", foreground="gray")
        self.input_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Button(main_frame, text="Browse", command=self.select_input_file).grid(row=0, column=2, padx=(10, 0), pady=5)
        
        # Target file size
        ttk.Label(main_frame, text="Target Size (KB):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.size_var = tk.StringVar(value="100")
        size_entry = ttk.Entry(main_frame, textvariable=self.size_var, width=15)
        size_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Output directory
        ttk.Label(main_frame, text="Output Directory:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.output_label = ttk.Label(main_frame, text="Same as input", foreground="gray")
        self.output_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        ttk.Button(main_frame, text="Choose", command=self.select_output_dir).grid(row=2, column=2, padx=(10, 0), pady=5)
        
        # Image format selection
        ttk.Label(main_frame, text="Output Format:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.format_var = tk.StringVar(value="JPEG")
        format_combo = ttk.Combobox(main_frame, textvariable=self.format_var, 
                                   values=["JPEG", "PNG", "WEBP"], state="readonly", width=12)
        format_combo.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Quality slider (for JPEG/WEBP)
        ttk.Label(main_frame, text="Initial Quality:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.quality_var = tk.IntVar(value=85)
        quality_scale = ttk.Scale(main_frame, from_=10, to=100, variable=self.quality_var, orient=tk.HORIZONTAL)
        quality_scale.grid(row=4, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        self.quality_label = ttk.Label(main_frame, text="85%")
        self.quality_label.grid(row=4, column=2, padx=(10, 0), pady=5)
        
        # Update quality label when slider moves
        quality_scale.configure(command=lambda v: self.quality_label.configure(text=f"{int(float(v))}%"))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Compress button
        self.compress_btn = ttk.Button(main_frame, text="Compress Image", command=self.start_compression)
        self.compress_btn.grid(row=6, column=0, columnspan=3, pady=10)
        
        # Result label
        self.result_label = ttk.Label(main_frame, text="", foreground="green")
        self.result_label.grid(row=7, column=0, columnspan=3, pady=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def select_input_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.input_path = file_path
            self.input_label.configure(text=os.path.basename(file_path), foreground="black")
    
    def select_output_dir(self):
        dir_path = filedialog.askdirectory(title="Select Output Directory")
        if dir_path:
            self.output_path = dir_path
            self.output_label.configure(text=os.path.basename(dir_path), foreground="black")
    
    def start_compression(self):
        if not self.input_path:
            messagebox.showerror("Error", "Please select an input image!")
            return
        
        try:
            target_size = int(self.size_var.get())
            if target_size < 1:
                raise ValueError("Target size must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid target size in KB!")
            return
        
        # Disable button and start progress
        self.compress_btn.configure(state='disabled')
        self.progress.start()
        self.result_label.configure(text="Compressing...", foreground="blue")
        
        # Run compression in separate thread to keep UI responsive
        thread = threading.Thread(target=self.compress_image, args=(target_size,))
        thread.daemon = True
        thread.start()
    
    def compress_image(self, target_size_kb):
        try:
            # Open the image
            with Image.open(self.input_path) as img:
                # Convert to RGB if necessary (for JPEG output)
                if self.format_var.get() == "JPEG" and img.mode in ("RGBA", "P", "LA"):
                    img = img.convert("RGB")
                
                # Determine output path
                base_name = os.path.splitext(os.path.basename(self.input_path))[0]
                extension = ".jpg" if self.format_var.get() == "JPEG" else f".{self.format_var.get().lower()}"
                
                if self.output_path:
                    output_file = os.path.join(self.output_path, f"{base_name}_compressed{extension}")
                else:
                    output_dir = os.path.dirname(self.input_path)
                    output_file = os.path.join(output_dir, f"{base_name}_compressed{extension}")
                
                # Compress the image
                final_path = self.compress_to_target_size(img, output_file, target_size_kb)
                
                # Get final file size
                final_size_kb = os.path.getsize(final_path) / 1024
                
                # Update UI in main thread
                self.root.after(0, lambda: self.compression_complete(final_path, final_size_kb, target_size_kb))
                
        except Exception as e:
            self.root.after(0, lambda: self.compression_error(str(e)))
    
    def compress_to_target_size(self, img, output_path, target_size_kb):
        target_size_bytes = target_size_kb * 1024
        format_name = self.format_var.get()
        
        # Initial quality
        quality = self.quality_var.get()
        
        # For PNG, we'll use optimization and resize if needed
        if format_name == "PNG":
            return self.compress_png(img, output_path, target_size_bytes)
        
        # For JPEG and WEBP, use quality-based compression
        best_quality = quality
        temp_path = output_path + ".temp"
        
        # Binary search for optimal quality
        min_quality = 10
        max_quality = quality
        
        for attempt in range(15):  # Limit attempts to prevent infinite loops
            # Save with current quality
            save_kwargs = {"format": format_name, "quality": quality, "optimize": True}
            
            if format_name == "JPEG":
                save_kwargs["progressive"] = True
            
            img.save(temp_path, **save_kwargs)
            
            current_size = os.path.getsize(temp_path)
            
            # If we're within 5% of target size, we're done
            if abs(current_size - target_size_bytes) / target_size_bytes < 0.05:
                break
            
            if current_size > target_size_bytes:
                # Too big, reduce quality
                max_quality = quality
                quality = (min_quality + quality) // 2
            else:
                # Too small, increase quality if possible
                if quality >= max_quality:
                    break
                min_quality = quality
                quality = (quality + max_quality) // 2
            
            # Prevent infinite loops
            if max_quality - min_quality < 2:
                break
        
        # If still too large, try resizing
        if os.path.getsize(temp_path) > target_size_bytes * 1.1:  # 10% tolerance
            resized_img = self.resize_for_target_size(img, target_size_bytes, format_name)
            resized_img.save(temp_path, **save_kwargs)
        
        # Move temp file to final location
        if os.path.exists(output_path):
            os.remove(output_path)
        os.rename(temp_path, output_path)
        
        return output_path
    
    def compress_png(self, img, output_path, target_size_bytes):
        # PNG compression strategy: optimize first, then resize if needed
        temp_path = output_path + ".temp"
        
        # Try with optimization first
        img.save(temp_path, "PNG", optimize=True)
        
        current_size = os.path.getsize(temp_path)
        
        # If still too large, resize the image
        if current_size > target_size_bytes:
            resized_img = self.resize_for_target_size(img, target_size_bytes, "PNG")
            resized_img.save(temp_path, "PNG", optimize=True)
        
        # Move temp file to final location
        if os.path.exists(output_path):
            os.remove(output_path)
        os.rename(temp_path, output_path)
        
        return output_path
    
    def resize_for_target_size(self, img, target_size_bytes, format_name):
        # Estimate size reduction needed based on pixel count reduction
        current_pixels = img.width * img.height
        
        # Start with 90% of original size
        scale_factor = 0.9
        
        for attempt in range(10):
            new_width = int(img.width * scale_factor)
            new_height = int(img.height * scale_factor)
            
            if new_width < 50 or new_height < 50:  # Minimum size limit
                break
            
            resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Test file size with resized image
            temp_path = "temp_test.tmp"
            try:
                if format_name == "PNG":
                    resized.save(temp_path, "PNG", optimize=True)
                else:
                    resized.save(temp_path, format_name, quality=self.quality_var.get(), optimize=True)
                
                test_size = os.path.getsize(temp_path)
                os.remove(temp_path)
                
                if test_size <= target_size_bytes * 1.1:  # 10% tolerance
                    return resized
                
                # Reduce scale factor for next attempt
                scale_factor *= 0.85
                
            except Exception:
                break
        
        # Return the last attempted resize
        final_width = max(50, int(img.width * scale_factor))
        final_height = max(50, int(img.height * scale_factor))
        return img.resize((final_width, final_height), Image.Resampling.LANCZOS)
    
    def compression_complete(self, output_path, final_size_kb, target_size_kb):
        self.progress.stop()
        self.compress_btn.configure(state='normal')
        
        result_text = f"✅ Success! Compressed to {final_size_kb:.1f} KB (target: {target_size_kb} KB)\nSaved: {output_path}"
        self.result_label.configure(text=result_text, foreground="green")
        
        messagebox.showinfo("Compression Complete", 
                           f"Image compressed successfully!\n\n"
                           f"Target size: {target_size_kb} KB\n"
                           f"Final size: {final_size_kb:.1f} KB\n"
                           f"Saved to: {output_path}")
    
    def compression_error(self, error_msg):
        self.progress.stop()
        self.compress_btn.configure(state='normal')
        self.result_label.configure(text=f"❌ Error: {error_msg}", foreground="red")
        messagebox.showerror("Compression Error", f"Failed to compress image:\n{error_msg}")
    
    def run(self):
        self.root.mainloop()

def main():
    # Check if PIL is available
    try:
        from PIL import Image
    except ImportError:
        print("Error: Pillow library is required!")
        print("Install it with: pip install Pillow")
        sys.exit(1)
    
    app = ImageCompressor()
    app.run()

if __name__ == "__main__":
    main()