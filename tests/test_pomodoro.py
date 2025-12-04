
import types
import pytest
import pomodoro_refactored as pomodoro

@pytest.fixture
def tk_app(monkeypatch):
    """Tworzy UI bez mainloop, mockuje PhotoImage i chowa okno."""
    monkeypatch.setattr(pomodoro, "PhotoImage", lambda file=None: object())
    win = pomodoro.create_ui()
    # ukryj okno, aby testy w CI/headless nie pokazywały GUI
    win.withdraw()
    yield win
    # zamknij po teście (ważne przy wielu testach)
    win.destroy()

def make_immediate_after():
    """Zastępuje window.after tak, aby wywołania działy się natychmiast (bez opóźnienia)."""
    def _after(ms, func, *args):
        # w prawdziwym Tk zwraca id timera; my możemy zwrócić placeholder
        func(*args)
        return "fake_timer_id"
    return _after

def make_step_after(recorder):
    """
    Wersja krokowa: nie wywołuje funkcji natychmiast,
    tylko zapisuje 'zaplanowane' zadania do listy recorder,
    aby test mógł je ręcznie 'odpalić'.
    """
    def _after(ms, func, *args):
        task = (ms, func, args)
        recorder.append(task)
        return f"fake_timer_id_{len(recorder)}"
    return _after

def make_after_cancel():
    """Prosta podmiana after_cancel – nic nie robi, ale jest wywoływalna."""
    def _after_cancel(timer_id):
        return None
    return _after_cancel


def test_reset_timer_resets_state(tk_app, monkeypatch):
    # przygotuj środowisko: zasymuluj, że jakiś timer istnieje
    pomodoro.timer = "fake_timer"
    monkeypatch.setattr(pomodoro.window, "after_cancel", make_after_cancel())

    # zmień widoczny stan przed resetem
    pomodoro.timer_label.config(text="Work", fg="black")
    pomodoro.canvas.itemconfig(pomodoro.timer_text, text="12:34")
    pomodoro.check_mark.config(text="✔✔")
    pomodoro.reps = 5

    pomodoro.reset_timer()

    # asercje
    assert pomodoro.timer_label.cget("text") == "Timer"
    assert pomodoro.timer_label.cget("fg") == pomodoro.GREEN
    # pobierz aktualny tekst z canvas text item
    # niestety Canvas nie ma prostego gettera; ale można odczytać przez 'itemcget'
    assert pomodoro.canvas.itemcget(pomodoro.timer_text, "text") == "00:00"
    assert pomodoro.check_mark.cget("text") == ""
    assert pomodoro.reps == 0


def test_start_timer_work_then_short_break(tk_app, monkeypatch):
    # after natychmiastowy, by countdown od razu ustawił tekst
    monkeypatch.setattr(pomodoro.window, "after", make_immediate_after())

    pomodoro.reps = 0
    pomodoro.start_timer()
    # reps=1 => Work
    assert pomodoro.timer_label.cget("text") == "Work"
    assert pomodoro.timer_label.cget("fg") == pomodoro.GREEN
    # canvas tekst po pierwszym countdown (0.5 min = 30 sek), powinno pokazać "0:30" na start
    assert pomodoro.canvas.itemcget(pomodoro.timer_text, "text") == "0:30"

    pomodoro.start_timer()
    # reps=2 => Short Break
    assert pomodoro.timer_label.cget("text") == "Break"
    assert pomodoro.timer_label.cget("fg") == pomodoro.PINK


def test_countdown_formats_seconds_with_leading_zero(tk_app, monkeypatch):
    monkeypatch.setattr(pomodoro.window, "after", make_immediate_after())

    pomodoro.countdown(9)
    assert pomodoro.canvas.itemcget(pomodoro.timer_text, "text") == "0:09"


def test_countdown_to_zero_triggers_next_and_updates_checkmarks(tk_app, monkeypatch):
    recorder = []
    monkeypatch.setattr(pomodoro.window, "after", make_step_after(recorder))
    monkeypatch.setattr(pomodoro.window, "after_cancel", make_after_cancel())

    pomodoro.reps = 1  # załóżmy, że właśnie pracowaliśmy (po pierwszym start_timer)
    pomodoro.countdown(0)

    # Zakończenie powinno: wywołać start_timer(), a potem policzyć sesje ✔
    # Tu 'start_timer' mogło zaplanować kolejne countdown przez after – mamy je w recorder.
    # Sprawdź check_mark:
    session_number = pomodoro.reps // 2  # po wywołaniu start_timer reps wzrasta
    assert pomodoro.check_mark.cget("text") == "✔" * session_number
    assert pomodoro.check_mark.cget("fg") == pomodoro.GREEN
    assert pomodoro.check_mark.cget("bg") == pomodoro.YELLOW


def test_long_break_on_eighth_rep(tk_app, monkeypatch):
    monkeypatch.setattr(pomodoro.window, "after", make_immediate_after())
    pomodoro.reps = 7
    pomodoro.start_timer()  # to ustawi reps=8
    assert pomodoro.timer_label.cget("text") == "Break"
    assert pomodoro.timer_label.cget("fg") == pomodoro.RED
    # na starcie odliczania powinno się ustawić "0:30" dla LONG_BREAK_MIN=0.5
    assert pomodoro.canvas.itemcget(pomodoro.timer_text, "text") == "0:30"

