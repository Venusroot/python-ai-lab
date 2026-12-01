"""
============================================================
FILEVIEW - UNIVERSAL FILE VIEWER
============================================================

DESCRIÇÃO:
Aplicação desktop desenvolvida em Python com CustomTkinter
para abrir e visualizar diferentes formatos de arquivos.

COMO UTILIZAR:

1. Instale as dependências necessárias:
pip install customtkinter pandas openpyxl pymupdf pillow py7zr rarfile

2. Execute a aplicação:
python main.py

3. Na tela inicial, escolha a categoria do arquivo desejado.

4. Clique em "Selecionar arquivo".

5. O Explorador de Arquivos do Windows será aberto.
Localize e selecione o arquivo que deseja visualizar.

6. O FileView identificará o formato e abrirá o visualizador
correspondente.

FORMATOS SUPORTADOS:

- Compactados: ZIP, RAR e 7Z.
- Planilhas: CSV, XLSX e XLS.
- Documentos: PDF.
- Imagens: PNG, JPG, JPEG, WEBP e BMP.
- Dados: JSON e XML.
- Textos: TXT e LOG.

OBSERVAÇÕES:

- A aplicação funciona localmente no computador.
- Os arquivos originais não são modificados.
- O visualizador de planilhas apresenta até 10.000 registros.
- O visualizador de compactados permite consultar os arquivos
- internos, sem extraí-los.
- Arquivos RAR podem exigir a instalação do UnRAR.
- Alguns formatos possuem limitações de visualização.

TECNOLOGIAS:
Python, CustomTkinter, Pandas, PyMuPDF, Pillow,
OpenPyXL, Py7zr e RarFile.

============================================================
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from PIL import Image, ImageTk
import pandas as pd
import fitz
import zipfile
import py7zr
import json
import xml.dom.minidom
import rarfile
import io

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class FileView(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("FileView - Universal Viewer")
        self.geometry("1100x720")
        self.minsize(850, 600)
        self.configure(fg_color="#111827")

        self.create_home()

    def create_home(self):

        for widget in self.winfo_children():
            widget.destroy()

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=35, pady=25)

        ctk.CTkLabel(
            header,
            text="FileView",
            font=("Segoe UI", 30, "bold")
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="UNIVERSAL FILE VIEWER",
            text_color="#9CA3AF"
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text="O que deseja visualizar?",
            font=("Segoe UI", 27, "bold")
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self,
            text="Selecione uma categoria para localizar seu arquivo.",
            text_color="#9CA3AF"
        ).pack(pady=(0, 30))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(expand=True, fill="both", padx=35, pady=10)

        for i in range(3):
            grid.grid_columnconfigure(i, weight=1)

        for i in range(2):
            grid.grid_rowconfigure(i, weight=1)

        categories = [
            ("📦", "Compactados", "ZIP, RAR, 7Z",
             "*.zip *.rar *.7z"),
            ("📊", "Planilhas", "CSV, XLSX, XLS",
             "*.csv *.xlsx *.xls"),
            ("📄", "PDF", "Documentos PDF",
             "*.pdf"),
            ("🖼️", "Imagens", "PNG, JPG, WEBP",
             "*.png *.jpg *.jpeg *.webp *.bmp"),
            ("💻", "Dados", "JSON, XML",
             "*.json *.xml"),
            ("📝", "Textos", "TXT, LOG",
             "*.txt *.log")
        ]

        for i, (icon, name, description, extensions) in enumerate(categories):

            card = ctk.CTkFrame(
                grid,
                fg_color="#1F2937",
                corner_radius=15
            )

            card.grid(
                row=i // 3,
                column=i % 3,
                padx=9,
                pady=9,
                sticky="nsew"
            )

            ctk.CTkLabel(
                card,
                text=icon,
                font=("Segoe UI Emoji", 34)
            ).pack(pady=(20, 5))

            ctk.CTkLabel(
                card,
                text=name,
                font=("Segoe UI", 17, "bold")
            ).pack(pady=5)

            ctk.CTkLabel(
                card,
                text=description,
                text_color="#9CA3AF"
            ).pack(pady=5)

            ctk.CTkButton(
                card,
                text="Selecionar arquivo",
                command=lambda ext=extensions: self.select_file(ext)
            ).pack(padx=20, pady=20, fill="x")

        ctk.CTkLabel(
            self,
            text="FileView • Universal File Viewer",
            text_color="#64748B"
        ).pack(pady=15)

    def select_file(self, extensions):

        path = filedialog.askopenfilename(
            title="Selecionar arquivo",
            filetypes=[
                ("Arquivos compatíveis", extensions),
                ("Todos os arquivos", "*.*")
            ]
        )

        if path:
            self.process_file(Path(path))

    def process_file(self, path):

        ext = path.suffix.lower()

        try:
            if ext == ".csv":
                self.open_table(pd.read_csv(
                    path, sep=None, engine="python", encoding="utf-8-sig"
                ), path.name)

            elif ext in [".xlsx", ".xls"]:
                self.open_excel(path)

            elif ext == ".pdf":
                self.open_pdf(path)

            elif ext in [".zip", ".rar", ".7z"]:
                self.open_archive(path)

            elif ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp"]:
                self.open_image(path)

            elif ext == ".json":
                with open(path, encoding="utf-8-sig") as f:
                    content = json.dumps(
                        json.load(f), indent=4, ensure_ascii=False
                    )
                self.open_text(content, path.name)

            elif ext == ".xml":
                with open(path, encoding="utf-8-sig") as f:
                    content = xml.dom.minidom.parseString(
                        f.read()
                    ).toprettyxml(indent="    ")
                self.open_text(content, path.name)

            elif ext in [".txt", ".log"]:
                with open(path, encoding="utf-8-sig") as f:
                    self.open_text(f.read(), path.name)

        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def new_window(self, title):

        win = ctk.CTkToplevel(self)
        win.title("FileView - " + title)
        win.geometry("1050x680")
        win.configure(fg_color="#111827")

        ctk.CTkButton(
            win,
            text="← Voltar",
            command=win.destroy
        ).pack(anchor="w", padx=15, pady=12)

        ctk.CTkLabel(
            win,
            text=title,
            font=("Segoe UI", 20, "bold")
        ).pack(pady=5)

        return win

    def open_table(self, df, title):

        win = self.new_window(title)

        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(expand=True, fill="both", padx=15, pady=15)

        columns = [str(c) for c in df.columns]

        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        for row in df.head(10000).itertuples(index=False, name=None):
            tree.insert("", "end", values=row)

        scroll_y = ttk.Scrollbar(
            frame, orient="vertical", command=tree.yview
        )
        scroll_x = ttk.Scrollbar(
            frame, orient="horizontal", command=tree.xview
        )

        tree.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

    def open_excel(self, path):

        excel = pd.ExcelFile(path)
        win = self.new_window(path.name)

        selector = ctk.CTkComboBox(
            win,
            values=excel.sheet_names,
            command=lambda sheet: load_sheet(sheet)
        )
        selector.pack(pady=10)
        selector.set(excel.sheet_names[0])

        area = ctk.CTkFrame(win, fg_color="transparent")
        area.pack(expand=True, fill="both")

        def load_sheet(sheet):

            for w in area.winfo_children():
                w.destroy()

            df = pd.read_excel(path, sheet_name=sheet)
            self.create_table(area, df)

        load_sheet(excel.sheet_names[0])

    def create_table(self, parent, df):

        columns = [str(c) for c in df.columns]

        tree = ttk.Treeview(
            parent,
            columns=columns,
            show="headings"
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        for row in df.head(10000).itertuples(index=False, name=None):
            tree.insert("", "end", values=row)

        tree.pack(expand=True, fill="both", padx=10, pady=10)

    def open_text(self, content, title):

        win = self.new_window(title)

        text = ctk.CTkTextbox(
            win,
            font=("Consolas", 13),
            wrap="none"
        )

        text.pack(expand=True, fill="both", padx=15, pady=15)
        text.insert("1.0", content)
        text.configure(state="disabled")

    def open_image(self, path):

        win = self.new_window(path.name)

        image = Image.open(path)
        image.thumbnail((950, 540))

        photo = ImageTk.PhotoImage(image)

        label = ctk.CTkLabel(win, text="", image=photo)
        label.image = photo
        label.pack(expand=True, fill="both", padx=15, pady=15)

    def open_pdf(self, path):

        doc = fitz.open(path)
        win = self.new_window(path.name)

        current = [0]
        zoom = [1.2]

        toolbar = ctk.CTkFrame(win, fg_color="transparent")
        toolbar.pack(fill="x", padx=15)

        page_label = ctk.CTkLabel(toolbar, text="")
        page_label.pack(side="left", padx=10)

        content = ctk.CTkScrollableFrame(win)
        content.pack(expand=True, fill="both", padx=15, pady=10)

        image_label = ctk.CTkLabel(content, text="")
        image_label.pack(pady=10)

        def render():

            page = doc.load_page(current[0])

            pix = page.get_pixmap(
                matrix=fitz.Matrix(zoom[0], zoom[0]),
                alpha=False
            )

            image = Image.open(
                io.BytesIO(pix.tobytes("png"))
            )

            photo = ImageTk.PhotoImage(image)
            image_label.configure(image=photo)
            image_label.image = photo

            page_label.configure(
                text=f"Página {current[0]+1} / {len(doc)}"
            )

        def move(value):
            current[0] = max(0, min(len(doc)-1, current[0]+value))
            render()

        def change_zoom(value):
            zoom[0] = max(0.5, min(3.0, zoom[0]+value))
            render()

        ctk.CTkButton(
            toolbar, text="Anterior",
            command=lambda: move(-1), width=85
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            toolbar, text="Próxima",
            command=lambda: move(1), width=85
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            toolbar, text="+",
            command=lambda: change_zoom(0.2), width=40
        ).pack(side="right", padx=3)

        ctk.CTkButton(
            toolbar, text="-",
            command=lambda: change_zoom(-0.2), width=40
        ).pack(side="right", padx=3)

        win.protocol(
            "WM_DELETE_WINDOW",
            lambda: (doc.close(), win.destroy())
        )

        render()

    def open_archive(self, path):

        ext = path.suffix.lower()

        if ext == ".zip":
            archive = zipfile.ZipFile(path)
            files = [
                (f.filename, f.file_size)
                for f in archive.infolist()
            ]

        elif ext == ".rar":
            archive = rarfile.RarFile(path)
            files = [
                (f.filename, f.file_size)
                for f in archive.infolist()
            ]

        else:
            archive = py7zr.SevenZipFile(path, mode="r")
            files = [
                (f.filename, getattr(f, "uncompressed", 0))
                for f in archive.list()
            ]

        win = self.new_window(path.name)

        tree = ttk.Treeview(
            win,
            columns=("name", "size"),
            show="headings"
        )

        tree.heading("name", text="Nome")
        tree.heading("size", text="Tamanho (bytes)")

        tree.column("name", width=600)
        tree.column("size", width=180)

        for name, size in files:
            tree.insert("", "end", values=(name, size))

        tree.pack(expand=True, fill="both", padx=20, pady=15)

        def close():
            if ext != ".7z":
                archive.close()
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", close)


if __name__ == "__main__":
    app = FileView()
    app.mainloop()
