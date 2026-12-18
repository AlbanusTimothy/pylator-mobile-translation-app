
from kivy.app import App

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.dropdown import DropDown
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.popup import Popup

from languages import values
from googletrans import Translator
import speech_recognition as sr


class ScreenTransition(Button):
    def __init__(self, screen, direction='up', goal='home', **kwargs):
        super().__init__(**kwargs)
        self.screen = screen
        self.direction = direction
        self.goal = goal

    def on_press(self):
        self.screen.manager.transition.direction = self.direction
        self.screen.manager.current = self.goal


class MainScr(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation='vertical',
            padding=20,
            spacing=20
        )

        layout.add_widget(
            Label(
                text="Welcome to Pylator",
                font_size='40sp'
            )
        )

        layout.add_widget(
            ScreenTransition(
                self,
                direction='left',
                goal='home',
                text="Start",
                size_hint=(0.5, 0.1),
                pos_hint={'center_x': 0.5}
            )
        )

        self.add_widget(layout)


class Home(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.translator = Translator()
        self.recognizer = sr.Recognizer()

        self.language_names = self.get_language_names()
        self.initUI()

    def get_language_names(self):
        if isinstance(values, dict):
            if values and all(
                len(str(key)) <= 3 and len(str(value)) > 3
                for key, value in values.items()
            ):
                return list(values.values())

            return list(values.keys())

        return list(values)

    def get_language_code(self, language):
        if isinstance(values, dict):
            if language in values:
                return values[language]

            for code, name in values.items():
                if name == language:
                    return code

        return language

    def initUI(self):
        layout = BoxLayout(
            orientation='vertical',
            padding=15,
            spacing=10
        )

        self.title = Label(
            text="Pylator Translator",
            font_size='35sp',
            size_hint=(1, 0.15)
        )

        layout.add_widget(self.title)

        language_layout = BoxLayout(
            orientation='horizontal',
            spacing=10,
            size_hint=(1, 0.15)
        )

        self.input_option = Button(
            text=self.get_default_language(),
            size_hint=(0.45, 1)
        )

        self.output_option = Button(
            text=self.get_default_language(),
            size_hint=(0.45, 1)
        )

        self.input_option.bind(on_release=self.show_input_languages)
        self.output_option.bind(on_release=self.show_output_languages)

        language_layout.add_widget(self.input_option)
        language_layout.add_widget(self.output_option)

        layout.add_widget(language_layout)

        self.input_box = TextInput(
            hint_text="Enter text to be translated",
            multiline=True,
            size_hint=(1, 0.25)
        )

        layout.add_widget(self.input_box)

        self.output_box = TextInput(
            hint_text="Translation will appear right here",
            readonly=True,
            multiline=True,
            size_hint=(1, 0.25)
        )

        layout.add_widget(self.output_box)

        self.btn_reverse = Button(
            text="Reverse Languages",
            size_hint=(1, 0.1)
        )
        self.btn_reverse.bind(on_press=self.reverse_text)

        self.btn_translate = Button(
            text="Translate",
            size_hint=(1, 0.1)
        )
        self.btn_translate.bind(on_press=self.translate_text)

        self.btn_speak = Button(
            text="Speak Translation",
            size_hint=(1, 0.1)
        )
        self.btn_speak.bind(on_press=self.speak_text)

        self.btn_microphone = Button(
            text="Use Microphone",
            size_hint=(1, 0.1)
        )
        self.btn_microphone.bind(on_press=self.recognize_speech)

        self.btn_reset = Button(
            text="Reset",
            size_hint=(1, 0.1)
        )
        self.btn_reset.bind(on_press=self.reset_text)

        layout.add_widget(self.btn_reverse)
        layout.add_widget(self.btn_translate)
        layout.add_widget(self.btn_speak)
        layout.add_widget(self.btn_microphone)
        layout.add_widget(self.btn_reset)

        self.add_widget(layout)

    def get_default_language(self):
        for language in self.language_names:
            if str(language).lower() == 'english':
                return language

        if self.language_names:
            return self.language_names[0]

        return 'English'

    def create_language_dropdown(self, button):
        dropdown = DropDown()

        for language in self.language_names:
            language_button = Button(
                text=str(language),
                size_hint_y=None,
                height=44
            )

            language_button.bind(
                on_release=lambda btn, selected=language: (
                    setattr(button, 'text', str(selected)),
                    dropdown.dismiss()
                )
            )

            dropdown.add_widget(language_button)

        dropdown.open(button)

    def show_input_languages(self, instance):
        self.create_language_dropdown(self.input_option)

    def show_output_languages(self, instance):
        self.create_language_dropdown(self.output_option)

    def translate_text(self, instance):
        text = self.input_box.text.strip()

        if not text:
            self.show_message(
                "Translation Error",
                "Please enter some text to translate."
            )
            return

        source_language = self.get_language_code(
            self.input_option.text
        )

        target_language = self.get_language_code(
            self.output_option.text
        )

        try:
            result = self.translator.translate(
                text,
                src=source_language,
                dest=target_language
            )

            self.output_box.text = result.text

        except Exception as error:
            self.show_message(
                "Translation Error",
                str(error)
            )

    def reverse_text(self, instance):
        input_language = self.input_option.text
        output_language = self.output_option.text

        self.input_option.text = output_language
        self.output_option.text = input_language

        input_text = self.input_box.text
        self.input_box.text = self.output_box.text
        self.output_box.text = input_text

    def speak_text(self, instance):
        text = self.output_box.text.strip()

        if not text:
            self.show_message(
                "Speech Error",
                "There is no translated text to speak."
            )
            return

        try:
            from plyer import tts
            tts.speak(text)

        except Exception:
            try:
                import pyttsx3

                engine = pyttsx3.init()
                engine.say(text)
                engine.runAndWait()

            except Exception as error:
                self.show_message(
                    "Speech Error",
                    str(error)
                )

    def recognize_speech(self, instance):
        try:
            with sr.Microphone() as source:
                self.show_message(
                    "Microphone",
                    "Listening... Please speak."
                )

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.5
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=15
                )

            language_code = self.get_language_code(
                self.input_option.text
            )

            recognized_text = self.recognizer.recognize_google(
                audio,
                language=language_code
            )

            self.input_box.text = recognized_text

        except sr.UnknownValueError:
            self.show_message(
                "Recognition Error",
                "Sorry, I could not understand your speech."
            )

        except sr.RequestError as error:
            self.show_message(
                "Recognition Error",
                str(error)
            )

        except Exception as error:
            self.show_message(
                "Microphone Error",
                str(error)
            )

    def reset_text(self, instance):
        self.input_box.text = ""
        self.output_box.text = ""

    def show_message(self, title, message):
        popup = Popup(
            title=title,
            content=Label(text=message),
            size_hint=(0.85, 0.35)
        )

        popup.open()


class PylatorApp(App):
    def build(self):
        screen_manager = ScreenManager()

        screen_manager.add_widget(
            MainScr(name='main')
        )

        screen_manager.add_widget(
            Home(name='home')
        )

        return screen_manager


if __name__ == '__main__':
    PylatorApp().run()
