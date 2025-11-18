import tkinter as tk
from tkinter import filedialog
import pygame
from pydub import AudioSegment
import numpy as np
import threading
import time

class MusicVisualizerApp:
    def __init__(self, parent):
        self.window = parent
        self.window.geometry('800x500')
        self.window.title("Music Visualizer")

        pygame.init()
        pygame.mixer.init()

        self.music_files = []
        self.current_song = None
        self.listbox = None
        self.select_page = None
        self.bar_canvas = None
        self.running = False

        self.selection_page()
    
    def music_select(self):
        files = filedialog.askopenfilenames(
            title="Select Music Files",
            filetypes=[("Audio Files", "*.mp3 *.wav")]
        )
        for file in files:
            if file not in self.music_files:
                self.music_files.append(file)
                self.listbox.insert(tk.END, file.split("/")[-1])

    def check(self):
        selection = self.listbox.curselection()
        if not selection:
            return
        else:
            self.visualizer()

    def play_music(self):
        selection = self.listbox.curselection()
        if selection:
            self.current_song = self.music_files[selection[0]]
            pygame.mixer.music.load(self.current_song)
            pygame.mixer.music.play()
            self.running = True
            threading.Thread(target=self.visualize_audio, daemon=True).start()
        

    def stop_music(self):
        pygame.mixer.music.stop()
        self.running = False
    
    def skip_music(self):
        self.stop_music()
        selection = self.listbox.curselection()
        if not self.music_files:
            return
        else:
            index = selection[0] + 1
            if index >= len(self.music_files):
                index = 0

        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(index)
        self.listbox.activate(index)

        
        self.current_song = self.music_files[index]
        pygame.mixer.music.load(self.current_song)
        pygame.mixer.music.play()
        self.running = True
        threading.Thread(target=self.visualize_audio, daemon=True).start()


    def previous_music(self):
        self.stop_music()
        selection = self.listbox.curselection()
        if not self.music_files:
            return
        if not selection:
            index = 0
        else:
            index = selection[0] - 1
            if index < 0:
                index = len(self.music_files) - 1

        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(index)
        self.listbox.activate(index)
        
        self.current_song = self.music_files[index]
        pygame.mixer.music.load(self.current_song)
        pygame.mixer.music.play()
        self.running = True
        threading.Thread(target=self.visualize_audio, daemon=True).start()

    def visualize_audio(self):
        sound = AudioSegment.from_file(self.current_song)
        samples = np.array(sound.get_array_of_samples())

        frame_rate = sound.frame_rate
        num_channels = sound.channels
        samples_per_ms = frame_rate * num_channels / 1000.0

        while self.running and pygame.mixer.music.get_busy():
            pos_ms = pygame.mixer.music.get_pos()
            if pos_ms < 0:
                break
        
            start = int(pos_ms * samples_per_ms)
            end = start + int(frame_rate * num_channels * 0.04)
            chunk = samples[start:end]
            if len(chunk) == 0:
                break

            self.window.after(0, self.draw_bars, chunk)
            time.sleep(0.03)

    def draw_bars(self, chunk):
        self.bar_canvas.delete("all")
        num_bars = 100
        canvas_height = 300
        canvas_width = 800
        bar_width = canvas_width // num_bars

        amplitudes = []
        segment_size = len(chunk) // num_bars
        for i in range(num_bars):
            start = i * segment_size
            end = start + segment_size
            segment = chunk[start:end]
            amplitude = np.abs(segment).mean() / (2**14.5)
            amplitudes.append(amplitude)
        amplitudes = np.array(amplitudes)

        if not hasattr(self, 'prev_amplitudes'):
            self.prev_amplitudes = np.zeros(num_bars)

        alpha = 0.4
        smooth_amplitudes = alpha * amplitudes + (1-alpha) * self.prev_amplitudes
        self.prev_amplitudes = smooth_amplitudes

        for i, amplitude in enumerate(smooth_amplitudes):
            height = int(amplitude * canvas_height)
            x0 = i * bar_width
            y0 = canvas_height - height
            x1 = x0 + bar_width
            y1 = canvas_height
            self.bar_canvas.create_rectangle(x0, y0, x1, y1, fill="#95D1FF", outline="")

    def visualizer(self):
        self.select_page.pack_forget()

        self.visualizer_page = tk.Frame(self.window, bg='black')
        self.visualizer_page.pack(fill="both", expand = True)

        self.bar_canvas = tk.Canvas(self.visualizer_page, bg="black", width=800, height=300)
        self.bar_canvas.pack(pady=35, padx=10)

        visualizer_buttons = tk.Frame(self.visualizer_page, bg="black")
        visualizer_buttons.pack(pady=1)

        previous_button = tk.Button(visualizer_buttons, command = self.previous_music, text="Previous", font=('Trebuchet MS', 15))
        previous_button.pack(side="left", padx=10)
        
        play_button = tk.Button(visualizer_buttons, command=self.play_music, text="Play", font=('Trebuchet MS', 15))
        play_button.pack(side="left", padx=10)

        skip_button = tk.Button(visualizer_buttons, command=self.skip_music, text="Skip", font=('Trebuchet MS', 15))
        skip_button.pack(side="right", padx=10)

        stop_button = tk.Button(visualizer_buttons, command=self.stop_music, text="Stop", font=('Trebuchet MS', 15))
        stop_button.pack(side="right", padx=10)

        back_button = tk.Button(self.visualizer_page, command=self.back_button, text="Back", font=("Trebuchet MS", 15))
        back_button.pack(pady=10)
    
    def back_button(self):
        self.stop_music()
        self.visualizer_page.pack_forget()
        self.selection_page()
    
    def selection_page(self):
        self.select_page = tk.Frame(self.window, bg="#95D1FF")
        self.select_page.pack(fill = "both", expand =True)

        label = tk.Label(self.select_page, text='Music Player', font=('Trebuchet MS', 40), bg="#95D1FF", fg="#FB6E00")
        label.pack(pady=10, fill="none")

        self.listbox = tk.Listbox(self.select_page, width=55, height=7, selectmode=tk.SINGLE, font=('Trebuchet MS', 16), borderwidth=10)
        self.listbox.pack(pady=15)

        button_frame = tk.Frame(self.select_page, bg='#95D1FF')
        button_frame.pack(pady=20)

        import_button = tk.Button(button_frame, text='Import', font=('Trebuchet MS', 20), command=self.music_select, bg='#FB6E00', fg='white')
        import_button.pack(side="left", padx=10)

        select_button = tk.Button(button_frame, text='Select', font=('Trebuchet MS', 20), command=self.check, bg='#FB6E00', fg='white')
        select_button.pack(side="right", padx=10)

if __name__ == "__main__":
    root = tk.Tk()
    MusicVisualizerApp(root)
    root.mainloop()
