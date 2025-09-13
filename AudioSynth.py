from tkinter import filedialog
from tkinter import messagebox
from git import Repo
from TTS.api import TTS

import customtkinter as ctk
import os
import threading
import vlc
import ffmpeg
import whisper
import torch
import subprocess

class App:

    warning = "Ce logiciel ne doit en aucun cas être utilisé à des fins malveillantes, le développeur ne pourra être considéré comme responsable !"

    code = (

        "Article 226-8 du Code pénal :\n\n"
        "Est puni d'un an d'emprisonnement et de 15 000 euros d'amende le fait de porter à la connaissance du public ou d'un tiers, par quelque voie que ce soit, le montage réalisé avec les paroles ou l'image d'une personne sans son consentement, s'il n'apparaît pas à l'évidence qu'il s'agit d'un montage ou s'il n'en est pas expressément fait mention.\n\n"
        "Est assimilé à l'infraction mentionnée au présent alinéa et puni des mêmes peines le fait de porter à la connaissance du public ou d'un tiers, par quelque voie que ce soit, un contenu visuel ou sonore généré par un traitement algorithmique et représentant l'image ou les paroles d'une personne, sans son consentement, s'il n'apparaît pas à l'évidence qu'il s'agit d'un contenu généré algorithmiquement ou s'il n'en est pas expressément fait mention.\n\n"
        "Ces peines sont portées à deux ans d'emprisonnement et à 45 000 euros d'amende lorsque les délits prévus au présent article ont été réalisés en utilisant un service de communication au public en ligne.\n\n"
        "Lorsque les délits prévus au présent article sont commis par la voie de la presse écrite ou audiovisuelle, les dispositions particulières des lois qui régissent ces matières sont applicables en ce qui concerne la détermination des personnes responsables"
    
    )

    messagebox.showwarning(title="AudioSynth :", message=warning)
    messagebox.showwarning(title="AudioSynth :", message=code)

    def __init__(self):

        self.internet()
        self.latentsync()
        self.gui()

    def internet(self):

        Internet().internet()

    def latentsync(self):
        
        LatentSync()

    def gui(self):

        GUI()

class Internet:

    def internet(self):

        ping = subprocess.run("ping google.com -n 1", stdout=subprocess.PIPE, shell=True, text=True)

        if "Envoi" in ping.stdout:

            pass

        else:

            messagebox.showwarning(title="AudioSynth :", message="Veuillez vous connecter à un réseau ayant un accès à Internet pour pouvoir utiliser AudioSynth !")
            quit()

class LatentSync:  
    
    script_path = os.path.dirname(os.path.abspath(__file__))

    lip_path = os.path.join(script_path, "lip_sync")
    checkpoints_path = os.path.join(lip_path, "checkpoints")

    latent_url = "https://github.com/bytedance/LatentSync.git"
    lip_directory = os.path.join(lip_path)

    if not os.path.exists(lip_directory):
        
        messagebox.showinfo("AudioSynth :", "LatentSync va être téléchargé pour que vous puissiez utiliser AudioSynth !")

        Repo.clone_from(latent_url, lip_directory)

        if os.path.exists(lip_directory):
            
            messagebox.showinfo("AudioSynth :", "LatentSync vient d'être téléchargé !")

            models_url = "https://huggingface.co/ByteDance/LatentSync-1.5"

            checkpoints_directory = os.path.join(checkpoints_path)

            messagebox.showinfo("AudioSynth :", "L'ensemble des modèles de LatentSync vont être téléchargés, cette opération peut prendre plusieurs minutes !")

            Repo.clone_from(models_url, checkpoints_directory)

            if os.path.exists(checkpoints_directory):

                messagebox.showinfo("AudioSynth :", "L'ensemble des modèles de LatentSync viennent d'être téléchargés !")

                pass

            else:

                messagebox.showerror("AudioSynth :", "L'ensemble des modèles de LatentSync n'ont pas pu être téléchargés !")

        else:

            messagebox.showerror("AudioSynth :", "LatentSync n'a pas pu être téléchargé !")

    elif os.path.exists(lip_directory):

        pass

class GUI:

    def __init__(self):

        self.audiosynth = ctk.CTk()
        ctk.set_appearance_mode("lightgray")

        self.audiosynth.title("AudioSynth :")
        self.audiosynth.geometry("1080x600")
        self.audiosynth.resizable(False, False)

        calibri_bold = ("Calibri", 15, "bold")

        self.title_frame = ctk.CTkFrame(self.audiosynth, width=540, height=50, fg_color="#3B8ED0")
        self.title_frame.place(x=10, y=10)

        self.title_label = ctk.CTkLabel(self.title_frame, text="Titre de la vidéo :", text_color="white", font=calibri_bold)
        self.title_label.pack(expand=True, fill="both", padx=10, pady=5)

        self.media_player = ctk.CTkFrame(self.audiosynth, width=540, height=300, fg_color="black")
        self.media_player.place(x=10, y=70)

        self.select_button = ctk.CTkButton(self.audiosynth, text="Sélectionner une vidéo.", width=540, height=50,corner_radius=20, fg_color="#00FF00", text_color="white", font=calibri_bold, command=self.select_video)
        self.select_button.place(x=10, y=390)

        self.processing_button = ctk.CTkButton(self.audiosynth, text="Effectuer le traitement de la vidéo.", width=540, height=50, corner_radius=20, fg_color="#DF0000", text_color="white", font=calibri_bold, command=self.thread)
        self.processing_button.place(x=10, y=450)

        self.player = Player(self.media_player)
        self.audio = Audio()
        self.video = Video(self.player, self.audio, self)

        self.processing_message = ctk.CTkTextbox(self.audiosynth, width=510, height=490, text_color="white")
        self.processing_message.place(x=560, y=10)

        self.progress_bar = ctk.CTkProgressBar(self.audiosynth, width=1060)
        self.progress_bar.place(x=10, y=510)
        self.progress_bar.set(0)

        self.play_button = ctk.CTkButton(self.audiosynth, text="▶", width=50, height=50, command=self.player.play)
        self.play_button.place(x=10, y=540)

        self.rewind_button = ctk.CTkButton(self.audiosynth, text="⏪", width=50, height=50, command=self.player.rewind)
        self.rewind_button.place(x=70, y=540)

        self.forward_button = ctk.CTkButton(self.audiosynth, text="⏩", width=50, height=50, command=self.player.forward)
        self.forward_button.place(x=130, y=540)

        self.volume_slider = ctk.CTkSlider(self.audiosynth, from_=0, to=100, width=200, command=self.player.volume)
        self.volume_slider.place(x=210, y=555)
        self.volume_slider.set(50)

        self.audiosynth.after(500, self.progression)
        self.audiosynth.mainloop()

    def select_video(self):

        file_path = filedialog.askopenfilename(title="Sélectionner une vidéo :", filetypes=[("MP4", "*.mp4")])
        file_path = os.path.abspath(file_path) if file_path else None

        if file_path:

            self.player.load(file_path)
            video_title = os.path.splitext(os.path.basename(file_path))[0]

            self.title_label.configure(text=f"Titre de la vidéo : {video_title}")

    def thread(self):

        thread = threading.Thread(target=self.video.video)
        thread.start()

    def progression(self):

        if self.player.player.is_playing():

            length = self.player.player.get_length()

            if length > 0:

                current_time = self.player.player.get_time()
                progress = max(0, min(current_time / length, 1))

                self.progress_bar.set(progress)

        if self.player.player.get_state() == vlc.State.Ended:

            self.player.restart()

        self.audiosynth.after(500, self.progression)

class Player:

    def __init__(self, media_frame):

        self.instance = vlc.Instance("--avcodec-hw=none", "--quiet")
        self.player = self.instance.media_player_new()
        self.player.set_hwnd(media_frame.winfo_id())
        self.file_path = None

    def load(self, file_path):

        self.file_path = file_path
        media = self.instance.media_new(file_path)
        self.player.set_media(media)
        self.player.play()

    def play(self):

        if self.player.is_playing():

            self.player.pause()

        else:

            self.player.play()

    def rewind(self):

        pos = self.player.get_time() - 5000
        self.player.set_time(max(pos, 0))

    def forward(self):

        pos = self.player.get_time() + 5000
        self.player.set_time(pos)

    def volume(self, value):

        self.player.audio_set_volume(int(value))

    def restart(self):

        if self.file_path:

            self.load(self.file_path)

class Audio:

    def __init__(self):

        script_path = os.path.dirname(os.path.abspath(__file__))
        lip_path = os.path.join(script_path, "lip_sync")

        self.audio_path = os.path.join(lip_path, "assets", "audio")
        self.xtts_path = os.path.join(lip_path, "assets", "xtts")

        for path in [self.audio_path, self.xtts_path]:

            if not os.path.exists(path):

                os.makedirs(path)

    def audio(self, file_path):

        file_path = os.path.abspath(file_path)
        audio_wav = os.path.abspath(os.path.join(self.audio_path, "audio.wav"))
        audio_xtts = os.path.abspath(os.path.join(self.xtts_path, "tts.wav"))

        ffmpeg.input(file_path).output(audio_wav, format="wav", acodec="pcm_s16le", ar="44100", ac="2").overwrite_output().run()

        messagebox.showinfo(title="AudioSynth :", message="L'audio de la vidéo vient d'être extrait !")
        return audio_wav, audio_xtts

    def tts(self, audio_wav, text):

        model = whisper.load_model("turbo")

        audio_data = whisper.load_audio(audio_wav)
        audio_data = whisper.pad_or_trim(audio_data)

        mel = whisper.log_mel_spectrogram(audio_data, n_mels=model.dims.n_mels).to(model.device)
        
        _, probs = model.detect_language(mel)
        lang = max(probs, key=probs.get)

        device = "cuda" if torch.cuda.is_available() else "cpu"
        
        model_tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
        audio_xtts = os.path.abspath(os.path.join(self.xtts_path, "tts.wav"))
        
        model_tts.tts_to_file(text=text.strip(), speaker_wav=audio_wav, language=lang, file_path=audio_xtts)

class Video:

    def __init__(self, player, audio, gui):
        
        self.player = player
        self.audio = audio
        self.gui = gui

    def video(self):

        if self.player.file_path is None:

            messagebox.showwarning(title="AudioSynth :", message="Veuillez sélectionner une vidéo !")
            return

        self.player.file_path = os.path.abspath(self.player.file_path)
        
        messagebox.showwarning(title="AudioSynth :", message="Votre vidéo est en cours de traitement.\nCette opération peut prendre plusieurs minutes.")

        audio_wav, audio_xtts = self.audio.audio(self.player.file_path)
        self.audio.tts(audio_wav, self.gui.processing_message.get("1.0", "end"))

        script_path = os.path.dirname(os.path.abspath(__file__))
        lip_path = os.path.join(script_path, "lip_sync")

        input_video = self.player.file_path
        input_audio = audio_xtts

        output_video = os.path.abspath(os.path.join(lip_path, "assets", "modified-" + os.path.basename(self.player.file_path)))

        inference = [

            "-m", "scripts.inference",
            "--unet_config_path", "configs/unet/stage2_efficient.yaml",
            "--inference_ckpt_path", "checkpoints/latentsync_unet.pt",
            "--inference_steps", "20",
            "--guidance_scale", "1.5",
            "--enable_deepcache",
            "--video_path", input_video,
            "--audio_path", input_audio,
            "--video_out_path", output_video
        
        ]

        venv_path = os.path.join(lip_path, "venv")
        venv_python = os.path.join(venv_path, "Scripts", "python.exe")

        if not os.path.exists(venv_path):

            venv_information = (

                "Pour pouvoir utiliser LatentSync, l'installation des dépendences doit être effectuer dans un environnement virtuel !\n\n"
                "Cette opération peut prendre plusieurs minutes, veuillez patienter !"
            
            )

            messagebox.showinfo(title="AudioSynth :", message=venv_information)

            venv_folder = subprocess.run(f'py -3.10 -m venv "{venv_path}"', cwd=lip_path, shell=True)

            if venv_folder.returncode == 0:

                messagebox.showinfo(title="AudioSynth :", message="L'environnement virtuel vient d'être créé !")

                pip_install = subprocess.run(f'"{venv_python}" -m pip install -r requirements.txt', cwd=lip_path, shell=True)

                if pip_install.returncode == 0:

                    messagebox.showinfo(title="AudioSynth :", message="Les dépendances ont été installées !")

                else:

                    messagebox.showerror(title="AudioSynth :", message="Les dépendances n'ont pas pu être installées !")
            else:

                messagebox.showerror(title="AudioSynth :", message="L'environnement virtuel n'a pas pu être créé !")

        else: 

            create_video = subprocess.run([venv_python] + inference, cwd=lip_path)

            if create_video.returncode == 0:

                audio_duration = float(ffmpeg.probe(input_audio)["format"]["duration"])
                ffmpeg.input(output_video).output(output_video, t=audio_duration, c="copy").overwrite_output().run()
                
                messagebox.showinfo(title="AudioSynth :", message="Votre vidéo vient d'être créée !")

            else:

                messagebox.showinfo(title="AudioSynth :", message="Votre vidéo n'a pas pu être créée !")

if __name__ == "__main__":

    App()