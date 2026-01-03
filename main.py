import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import threading
import organizer
import os
import locales

class FileOrganizerApp:
    def __init__(self, root):
        self.root = root
        
        # Default Settings
        self.current_lang = 'zh' # Default to Chinese
        self.conflict_mode = 'timestamp'
        self.t = locales.TRANSLATIONS[self.current_lang]
        
        # Theme Setup
        self.style = ttk.Style()
        if 'vista' in self.style.theme_names():
            self.style.theme_use('vista')
        
        self.root.title(self.t['title'])
        self.root.geometry("700x700")

        # Menu
        self.menubar = tk.Menu(root)
        self.settings_menu = tk.Menu(self.menubar, tearoff=0)
        self.settings_menu.add_command(label=self.t['menu_prefs'], command=self.open_preferences)
        self.menubar.add_cascade(label=self.t['menu_settings'], menu=self.settings_menu)
        self.root.config(menu=self.menubar)

        # Create Notebook (Tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)

        # Tab 1: Organize
        self.tab_organize = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_organize, text=self.t['tab_organize'])
        self.setup_organize_tab()

        # Tab 2: Cleanup
        self.tab_cleanup = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_cleanup, text=self.t['tab_cleanup'])
        self.setup_cleanup_tab()

        # Shared Log (Bottom)
        self.frame_log_ctrl = ttk.Frame(root)
        self.frame_log_ctrl.pack(fill='x', padx=10, pady=(5,0))

        self.lbl_log = ttk.Label(self.frame_log_ctrl, text=self.t['lbl_log'])
        self.lbl_log.pack(side='left')

        self.btn_clear_log = ttk.Button(self.frame_log_ctrl, text=self.t['clear_log'], command=self.clear_log)
        self.btn_clear_log.pack(side='right')
        
        self.txt_log = scrolledtext.ScrolledText(root, state='disabled', height=10)
        self.txt_log.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    def update_ui_text(self):
        self.t = locales.TRANSLATIONS[self.current_lang]
        self.root.title(self.t['title'])
        self.menubar.entryconfig(1, label=self.t['menu_settings'])
        self.settings_menu.entryconfig(0, label=self.t['menu_prefs'])
        
        self.notebook.tab(0, text=self.t['tab_organize'])
        self.notebook.tab(1, text=self.t['tab_cleanup'])

        self.lbl_source.config(text=self.t['lbl_source'])
        self.lbl_dest.config(text=self.t['lbl_dest'])
        self.lbl_types.config(text=self.t['lbl_types'])
        self.lbl_ext.config(text=self.t['lbl_ext'])
        self.btn_start.config(text=self.t['start_org'])
        
        self.lbl_clean_info.config(text=self.t['lbl_clean_info'])
        self.lbl_clean_target.config(text=self.t['lbl_clean_target'])
        self.lbl_ignore.config(text=self.t['lbl_ignore'])
        self.btn_cleanup.config(text=self.t['start_clean'])
        
        self.lbl_log.config(text=self.t['lbl_log'])
        self.btn_clear_log.config(text=self.t['clear_log'])
        
        # Loop through browses
        for btn in self.browse_buttons:
            btn.config(text=self.t['browse'])

    def setup_organize_tab(self):
        self.browse_buttons = []

        # Source Directory
        self.lbl_source = ttk.Label(self.tab_organize, text=self.t['lbl_source'])
        self.lbl_source.pack(anchor='w', padx=10, pady=(10, 0))
        
        frame_source = ttk.Frame(self.tab_organize)
        frame_source.pack(fill='x', padx=10, pady=5)
        
        self.entry_source = ttk.Entry(frame_source)
        self.entry_source.pack(side='left', fill='x', expand=True)
        
        btn_browse_source = ttk.Button(frame_source, text=self.t['browse'], command=lambda: self.browse_dir(self.entry_source))
        btn_browse_source.pack(side='right', padx=(5, 0))
        self.browse_buttons.append(btn_browse_source)

        # Destination Directory
        self.lbl_dest = ttk.Label(self.tab_organize, text=self.t['lbl_dest'])
        self.lbl_dest.pack(anchor='w', padx=10, pady=(10, 0))
        
        frame_dest = ttk.Frame(self.tab_organize)
        frame_dest.pack(fill='x', padx=10, pady=5)
        
        self.entry_dest = ttk.Entry(frame_dest)
        self.entry_dest.pack(side='left', fill='x', expand=True)
        
        btn_browse_dest = ttk.Button(frame_dest, text=self.t['browse'], command=lambda: self.browse_dir(self.entry_dest))
        btn_browse_dest.pack(side='right', padx=(5, 0))
        self.browse_buttons.append(btn_browse_dest)

        # Common Types Checkboxes
        self.lbl_types = ttk.Label(self.tab_organize, text=self.t['lbl_types'])
        self.lbl_types.pack(anchor='w', padx=10, pady=(10, 0))

        frame_checks = ttk.Frame(self.tab_organize)
        frame_checks.pack(fill='x', padx=10, pady=5)

        self.check_vars = {}
        common_types = {
            "Images": ["jpg", "jpeg", "png", "gif", "bmp", "webp", "heic"],
            "Videos": ["mp4", "mkv", "avi", "mov", "wmv", "flv"],
            "Documents": ["pdf", "doc", "docx", "txt", "xls", "xlsx", "ppt", "pptx", "csv"],
            "Audio": ["mp3", "wav", "flac", "aac", "ogg"],
            "Archives": ["zip", "rar", "7z", "tar", "gz"]
        }

        col = 0
        row = 0
        for name, exts in common_types.items():
            var = tk.BooleanVar()
            self.check_vars[name] = (var, exts)
            cb = ttk.Checkbutton(frame_checks, text=name, variable=var)
            cb.grid(row=row, column=col, sticky='w', padx=5)
            col += 1
            if col > 2:
                col = 0
                row += 1

        # Additional Extensions
        self.lbl_ext = ttk.Label(self.tab_organize, text=self.t['lbl_ext'])
        self.lbl_ext.pack(anchor='w', padx=10, pady=(10, 0))
        
        self.entry_ext = ttk.Entry(self.tab_organize)
        self.entry_ext.pack(fill='x', padx=10, pady=5)

        # Start Button
        self.btn_start = ttk.Button(self.tab_organize, text=self.t['start_org'], command=self.start_organizing)
        self.btn_start.pack(fill='x', padx=10, pady=20)

    def setup_cleanup_tab(self):
        self.lbl_clean_info = ttk.Label(self.tab_cleanup, text=self.t['lbl_clean_info'], wraplength=500, justify='left')
        self.lbl_clean_info.pack(anchor='w', padx=10, pady=10)

        # Target Directory
        self.lbl_clean_target = ttk.Label(self.tab_cleanup, text=self.t['lbl_clean_target'])
        self.lbl_clean_target.pack(anchor='w', padx=10, pady=(5, 0))
        
        frame_clean_target = ttk.Frame(self.tab_cleanup)
        frame_clean_target.pack(fill='x', padx=10, pady=5)
        
        self.entry_cleanup_target = ttk.Entry(frame_clean_target)
        self.entry_cleanup_target.pack(side='left', fill='x', expand=True)
        
        btn_browse_clean = ttk.Button(frame_clean_target, text=self.t['browse'], command=lambda: self.browse_dir(self.entry_cleanup_target))
        btn_browse_clean.pack(side='right', padx=(5, 0))
        self.browse_buttons.append(btn_browse_clean)

        # Ignorable Extensions
        self.lbl_ignore = ttk.Label(self.tab_cleanup, text=self.t['lbl_ignore'])
        self.lbl_ignore.pack(anchor='w', padx=10, pady=(10, 0))
        
        self.entry_ignore = ttk.Entry(self.tab_cleanup)
        self.entry_ignore.insert(0, ".torrent, .tmp, .ini, .db") # Defaults
        self.entry_ignore.pack(fill='x', padx=10, pady=5)

        # Cleanup Button
        self.btn_cleanup = ttk.Button(self.tab_cleanup, text=self.t['start_clean'], command=self.start_cleanup)
        self.btn_cleanup.pack(fill='x', padx=10, pady=20)

    def open_preferences(self):
        pref_win = tk.Toplevel(self.root)
        pref_win.title(self.t['pref_title'])
        pref_win.geometry("300x200")
        
        # Language
        ttk.Label(pref_win, text=self.t['pref_lang']).pack(anchor='w', padx=10, pady=(10, 5))
        lang_var = tk.StringVar(value=self.current_lang)
        lang_combo = ttk.Combobox(pref_win, textvariable=lang_var, state='readonly')
        lang_combo['values'] = ('en', 'zh')
        lang_combo.pack(fill='x', padx=10)
        
        # Conflict Mode
        ttk.Label(pref_win, text=self.t['pref_conflict']).pack(anchor='w', padx=10, pady=(10, 5))
        conflict_map = {
            'timestamp': self.t['mode_timestamp'],
            'counter': self.t['mode_counter'],
            'overwrite': self.t['mode_overwrite'],
            'skip': self.t['mode_skip']
        }
        # Inverse map for saving
        inv_conflict_map = {v: k for k, v in conflict_map.items()}
        
        conflict_combo = ttk.Combobox(pref_win, state='readonly')
        conflict_combo['values'] = list(conflict_map.values())
        conflict_combo.set(conflict_map.get(self.conflict_mode, self.conflict_mode))
        conflict_combo.pack(fill='x', padx=10)
        
        def save_prefs():
            self.current_lang = lang_var.get()
            
            selected_mode_text = conflict_combo.get()
            self.conflict_mode = inv_conflict_map.get(selected_mode_text, 'timestamp')
            
            self.update_ui_text()
            pref_win.destroy()
            
        ttk.Button(pref_win, text=self.t['save'], command=save_prefs).pack(pady=20)

    def browse_dir(self, entry_widget):
        directory = filedialog.askdirectory()
        if directory:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, directory)

    def log(self, message):
        self.txt_log.config(state='normal')
        self.txt_log.insert(tk.END, message + "\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state='disabled')
        
    def clear_log(self):
        self.txt_log.config(state='normal')
        self.txt_log.delete(1.0, tk.END)
        self.txt_log.config(state='disabled')

    def start_organizing(self):
        source = self.entry_source.get().strip()
        dest = self.entry_dest.get().strip()
        manual_ext_str = self.entry_ext.get().strip()

        if not source or not dest:
            messagebox.showerror("Error", self.t['err_fill_all'])
            return

        extensions = []
        # Add checkbox extensions
        for name, (var, exts) in self.check_vars.items():
            if var.get():
                extensions.extend(exts)
        
        # Add manual extensions
        if manual_ext_str:
            extensions.extend([e.strip() for e in manual_ext_str.split(',') if e.strip()])
        
        if not extensions:
            messagebox.showerror("Error", self.t['err_no_ext'])
            return
            
        self.btn_start.config(state='disabled')
        self.log(self.t['log_start_org'].format(exts=extensions))
        
        thread = threading.Thread(target=self.run_organize_logic, args=(source, dest, extensions))
        thread.start()

    def run_organize_logic(self, source, dest, extensions):
        organizer.scan_and_move(source, dest, extensions, self.log, conflict_mode=self.conflict_mode)
        self.root.after(0, lambda: self.btn_start.config(state='normal'))

    def start_cleanup(self):
        target = self.entry_cleanup_target.get().strip()
        ignore_str = self.entry_ignore.get().strip()

        if not target:
            messagebox.showerror("Error", self.t['err_no_target'])
            return
        
        confirm_msg = self.t['confirm_cleanup'].format(target=target, ignore=ignore_str)
        if not messagebox.askyesno("Confirm Cleanup", confirm_msg):
            return

        ignore_exts = [e.strip() for e in ignore_str.split(',') if e.strip()]

        self.btn_cleanup.config(state='disabled')
        self.log(self.t['log_start_clean'].format(target=target))
        
        thread = threading.Thread(target=self.run_cleanup_logic, args=(target, ignore_exts))
        thread.start()

    def run_cleanup_logic(self, target, ignore_exts):
        organizer.cleanup_folders(target, ignore_exts, self.log)
        self.root.after(0, lambda: self.btn_cleanup.config(state='normal'))

if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerApp(root)
    root.mainloop()
