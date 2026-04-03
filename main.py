import flet as ft
import qrcode
from PIL import Image as PILImage
import os
import shutil
from datetime import datetime
import tempfile

def main(page: ft.Page):
    page.title = "Генератор QR"
    page.bgcolor = "#f7f5f2"
    page.window_width = 520
    page.window_height = 580
    page.window_resizable = False
    page.padding = 20
    
    current_qr_path = None
    pending_save_path = None  # временное хранилище результата диалога
    
    # FilePicker и его обработчик
    file_picker = ft.FilePicker()
    page.overlay.append(file_picker)
    
    def on_file_picker_result(e: ft.FilePickerResultEvent):
        nonlocal pending_save_path
        if e.path:
            # Сохраняем выбранный путь
            pending_save_path = e.path
        else:
            pending_save_path = None  # отмена
        page.update()  # чтобы выйти из цикла ожидания
    
    file_picker.on_result = on_file_picker_result
    
    def wait_for_file_picker():
        """Ожидает, пока пользователь выберет файл или закроет диалог."""
        nonlocal pending_save_path
        pending_save_path = None
        # Запускаем цикл ожидания (не блокирует GUI, т.к. page.update() обрабатывает события)
        while pending_save_path is None:
            page.update()  # важно: даём обработать события диалога
            # маленькая задержка, чтобы не грузить процессор
            import time
            time.sleep(0.05)
        result = pending_save_path
        pending_save_path = None
        return result
    
    def generate_qr(e):
        nonlocal current_qr_path
        url = url_input.value
        if not url:
            page.snack_bar = ft.SnackBar(ft.Text("Введите ссылку"), bgcolor="#e74c3c")
            page.snack_bar.open = True
            page.update()
            return
        
        try:
            # Удаляем старый временный файл
            if current_qr_path and os.path.exists(current_qr_path):
                os.unlink(current_qr_path)
            
            qr = qrcode.QRCode(version=5, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=8, border=2)
            qr.add_data(url)
            qr.make(fit=True)
            
            qr_image = qr.make_image(fill_color="#1e1919", back_color="#f7f5f2")
            qr_image = qr_image.resize((280, 280), PILImage.Resampling.LANCZOS)
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            qr_image.save(temp_file.name, 'PNG', dpi=(300, 300))
            temp_file.close()
            
            qr_display.src = temp_file.name
            qr_display.visible = True
            current_qr_path = temp_file.name
            
            page.update()
            page.snack_bar = ft.SnackBar(ft.Text("QR код готов!"), bgcolor="#2ecc71")
            page.snack_bar.open = True
            page.update()
            
        except Exception as ex:
            page.snack_bar = ft.SnackBar(ft.Text(f"Ошибка: {ex}"), bgcolor="#e74c3c")
            page.snack_bar.open = True
            page.update()
    
    def save_to_png(e):
        if not current_qr_path:
            page.snack_bar = ft.SnackBar(ft.Text("Сначала создайте QR код"), bgcolor="#e74c3c")
            page.snack_bar.open = True
            page.update()
            return
        
        suggested_name = f"qr_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        # Открываем диалог сохранения
        file_picker.save_file(
            file_name=suggested_name,
            allowed_extensions=["png"],
            dialog_title="Сохранить QR код"
        )
        
        # Ожидаем выбора пользователя
        save_path = wait_for_file_picker()
        
        if save_path:
            try:
                shutil.copy2(current_qr_path, save_path)
                page.snack_bar = ft.SnackBar(ft.Text(f"Сохранено: {os.path.basename(save_path)}"), bgcolor="#2ecc71")
            except Exception as ex:
                page.snack_bar = ft.SnackBar(ft.Text(f"Ошибка сохранения: {ex}"), bgcolor="#e74c3c")
        else:
            page.snack_bar = ft.SnackBar(ft.Text("Сохранение отменено"), bgcolor="#3498db")
        
        page.snack_bar.open = True
        page.update()
    
    def clear_all(e):
        nonlocal current_qr_path
        url_input.value = ""
        qr_display.visible = False
        if current_qr_path and os.path.exists(current_qr_path):
            try:
                os.unlink(current_qr_path)
            except:
                pass
        current_qr_path = None
        page.update()
        page.snack_bar = ft.SnackBar(ft.Text("Очищено"), bgcolor="#3498db")
        page.snack_bar.open = True
        page.update()
    
    # Элементы интерфейса
    title = ft.Text("Генератор QR", size=32, weight=ft.FontWeight.BOLD, color="#1e1919")
    
    url_input = ft.TextField(
        hint_text="вставьте ссылку...",
        border_color="#1e1919",
        border_width=2,
        border_radius=8,
        bgcolor="#f7f5f2",
        width=460,
        height=50,
        text_size=13,
        content_padding=10,
    )
    
    generate_btn = ft.ElevatedButton(
        "Сгенерировать", on_click=generate_qr, bgcolor="#0061fe", color="white",
        icon=ft.Icons.QR_CODE_SCANNER, width=160, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6))
    )
    
    save_btn = ft.ElevatedButton(
        "Сохранить", on_click=save_to_png, bgcolor="#0061fe", color="white",
        icon=ft.Icons.SAVE_ALT, width=140, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6))
    )
    
    clear_btn = ft.ElevatedButton(
        "Очистить", on_click=clear_all, bgcolor="#0061fe", color="white",
        icon=ft.Icons.CLEAR_ALL, width=130, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6))
    )
    
    qr_display = ft.Image(width=280, height=280, visible=False, fit=ft.ImageFit.CONTAIN)
    
    qr_container = ft.Container(
        content=qr_display,
        border=ft.border.all(2, "#1e1919"),
        border_radius=10,
        padding=10,
        bgcolor="#f7f5f2",
        width=310,
        height=310,
    )
    
    page.add(
        ft.Column(
            [
                title,
                ft.Container(height=20),
                url_input,
                ft.Container(height=20),
                ft.Row([generate_btn, save_btn, clear_btn], alignment=ft.MainAxisAlignment.CENTER, spacing=12),
                ft.Container(height=25),
                qr_container,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0,
        )
    )

if __name__ == "__main__":
    ft.app(target=main)