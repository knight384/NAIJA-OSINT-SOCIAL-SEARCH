import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
from urllib.parse import quote
import os
import webbrowser

from config import Config
from logger import logger
from utils import create_session
from platforms import get_platforms
from browser import setup_driver
from search_engine import perform_search
from ai_summary import generate_summary
from google_dorks import get_basic_dorks, get_advanced_dorks

class SocialSearchEngine:
    def __init__(self, root):
        self.root = root
        self.root.title("Unified Social Search Engine")
        self.root.geometry("1300x800")
        self.root.configure(bg='#f0f2f5')
        
        # Initialize delay_var with default value
        self.delay_var = tk.DoubleVar(value=Config.DEFAULT_DELAY)
        
        # Platform data with social media platforms
        self.platforms = get_platforms()
        
        # OpenAI API setup (can be None if not configured)
        self.openai_api_key = Config.OPENAI_API_KEY
        
        # Setup requests session with retry logic
        self.session = create_session()
        
        # Selenium driver setup
        self.driver = setup_driver()
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#3a86ff', height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="Unified Social Search", font=('Arial', 20, 'bold'), 
                              fg='white', bg='#3a86ff')
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        # Settings button
        settings_btn = tk.Button(header_frame, text="Settings", command=self.open_settings,
                                font=('Arial', 10), bg='#2563eb', fg='white',
                                relief=tk.FLAT, padx=10, pady=5)
        settings_btn.pack(side=tk.RIGHT, padx=20, pady=20)
        
        # Search frame
        search_frame = tk.Frame(self.root, bg='#f0f2f5')
        search_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Username search
        tk.Label(search_frame, text="Enter Username:", font=('Arial', 12), 
                bg='#f0f2f5').grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        self.username_var = tk.StringVar()
        username_entry = tk.Entry(search_frame, textvariable=self.username_var, font=('Arial', 12), 
                                 width=25, relief=tk.GROOVE, bd=2)
        username_entry.grid(row=0, column=1, padx=5, pady=5)
        username_entry.bind('<Return>', lambda e: self.start_search())
        
        search_btn = tk.Button(search_frame, text="Search", command=self.start_search,
                              font=('Arial', 12, 'bold'), bg='#3a86ff', fg='white',
                              relief=tk.FLAT, padx=15, pady=5)
        search_btn.grid(row=0, column=2, padx=10, pady=5)
        
        # Google Dorking column
        tk.Label(search_frame, text="Google Dorking:", font=('Arial', 12), 
                bg='#f0f2f5').grid(row=0, column=3, sticky=tk.W, padx=(20, 5), pady=5)
        
        dork_btn = tk.Button(search_frame, text="Search Google", command=self.google_dork_search,
                            font=('Arial', 10, 'bold'), bg='#0f9d58', fg='white',
                            relief=tk.FLAT, padx=10, pady=5)
        dork_btn.grid(row=0, column=4, padx=5, pady=5)
        
        dork_advanced_btn = tk.Button(search_frame, text="Advanced Dorking", command=self.open_dorking_window,
                                     font=('Arial', 10), bg='#0f9d58', fg='white',
                                     relief=tk.FLAT, padx=10, pady=5)
        dork_advanced_btn.grid(row=0, column=5, padx=5, pady=5)
        
        # Configure grid weights to center the elements
        search_frame.columnconfigure(0, weight=1)
        search_frame.columnconfigure(6, weight=1)
        
        # Platform selection
        platform_frame = tk.Frame(self.root, bg='#f0f2f5')
        platform_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(platform_frame, text="Select Platforms:", font=('Arial', 12), 
                bg='#f0f2f5').pack(anchor=tk.W)
        
        # Create a canvas with scrollbar for platform selection
        platform_canvas = tk.Canvas(platform_frame, height=100, bg='#f0f2f5', highlightthickness=0)
        scrollbar = ttk.Scrollbar(platform_frame, orient=tk.VERTICAL, command=platform_canvas.yview)
        self.platform_scroll_frame = ttk.Frame(platform_canvas)
        
        self.platform_scroll_frame.bind(
            "<Configure>",
            lambda e: platform_canvas.configure(scrollregion=platform_canvas.bbox("all"))
        )
        
        platform_canvas.create_window((0, 0), window=self.platform_scroll_frame, anchor="nw")
        platform_canvas.configure(yscrollcommand=scrollbar.set)
        
        platform_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Create checkboxes for each platform
        self.platform_vars = {}
        for i, platform in enumerate(self.platforms):
            var = tk.BooleanVar(value=True)
            self.platform_vars[platform['name']] = var
            cb = tk.Checkbutton(self.platform_scroll_frame, text=platform['name'], variable=var,
                               bg='#f0f2f5', font=('Arial', 9))
            cb.grid(row=i//5, column=i%5, sticky=tk.W, padx=5, pady=2)
        
        # Progress frame
        self.progress_frame = tk.Frame(self.root, bg='#f0f2f5')
        self.progress_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.progress_label = tk.Label(self.progress_frame, text="Ready to search", 
                                      font=('Arial', 10), bg='#f0f2f5', fg='#666')
        self.progress_label.pack(anchor=tk.W)
        
        self.progress = ttk.Progressbar(self.progress_frame, mode='determinate')
        self.progress.pack(fill=tk.X, pady=5)
        
        # Results frame
        results_frame = tk.Frame(self.root, bg='#f0f2f5')
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Results area
        tk.Label(results_frame, text="Search Results", font=('Arial', 12, 'bold'), 
                bg='#f0f2f5').pack(anchor=tk.W)
        
        # Treeview for results
        columns = ('platform', 'status', 'url', 'last_updated')
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=12)
        
        self.results_tree.heading('platform', text='Platform')
        self.results_tree.heading('status', text='Status')
        self.results_tree.heading('url', text='Profile URL')
        self.results_tree.heading('last_updated', text='Last Updated')
        
        self.results_tree.column('platform', width=150)
        self.results_tree.column('status', width=100)
        self.results_tree.column('url', width=350)
        self.results_tree.column('last_updated', width=150)
        
        # Scrollbar for treeview
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind double click to open URL
        self.results_tree.bind('<Double-1>', self.open_url)
        
        # AI Summary frame
        summary_frame = tk.Frame(self.root, bg='#f0f2f5')
        summary_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(summary_frame, text="AI Summary", font=('Arial', 12, 'bold'), 
                bg='#f0f2f5').pack(anchor=tk.W)
        
        self.summary_text = scrolledtext.ScrolledText(summary_frame, height=5, font=('Arial', 10),
                                                     relief=tk.GROOVE, bd=1)
        self.summary_text.pack(fill=tk.X, pady=5)
        self.summary_text.insert(tk.END, "Summary will appear here after search completes.")
        self.summary_text.configure(state=tk.DISABLED)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, 
                             anchor=tk.W, bg='#e5e7eb', fg='#4b5563')
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def open_settings(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("400x400")
        settings_window.configure(bg='#f0f2f5')
        
        tk.Label(settings_window, text="OpenAI API Key:", font=('Arial', 12), 
                bg='#f0f2f5').pack(anchor=tk.W, padx=20, pady=(20, 5))
        
        api_key_var = tk.StringVar(value=self.openai_api_key or "")
        api_key_entry = tk.Entry(settings_window, textvariable=api_key_var, font=('Arial', 12), 
                                width=40, show="*", relief=tk.GROOVE, bd=1)
        api_key_entry.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(settings_window, text="Leave blank to disable AI summaries", font=('Arial', 9), 
                bg='#f0f2f5', fg='#666').pack(anchor=tk.W, padx=20)
        
        # Connection settings
        tk.Label(settings_window, text="Request Delay (seconds):", font=('Arial', 12), 
                bg='#f0f2f5').pack(anchor=tk.W, padx=20, pady=(20, 5))
        
        delay_scale = tk.Scale(settings_window, from_=0.1, to=5, resolution=0.1, orient=tk.HORIZONTAL,
                              variable=self.delay_var, bg='#f0f2f5', length=300)
        delay_scale.pack(fill=tk.X, padx=20, pady=5)
        
        current_delay_label = tk.Label(settings_window, text=f"Current delay: {self.delay_var.get()} seconds", 
                                     font=('Arial', 10), bg='#f0f2f5')
        current_delay_label.pack(anchor=tk.W, padx=20, pady=5)
        
        def update_delay_label(_):
            current_delay_label.config(text=f"Current delay: {self.delay_var.get()} seconds")
        
        self.delay_var.trace_add("write", update_delay_label)
        
        def save_settings():
            new_key = api_key_var.get().strip()
            if new_key:
                self.openai_api_key = new_key
                os.environ["OPENAI_API_KEY"] = new_key
                messagebox.showinfo("Settings", "API key saved successfully!")
            else:
                self.openai_api_key = None
                messagebox.showinfo("Settings", "AI summaries disabled.")
            settings_window.destroy()
        
        save_btn = tk.Button(settings_window, text="Save", command=save_settings,
                            font=('Arial', 12), bg='#3a86ff', fg='white',
                            relief=tk.FLAT, padx=15, pady=5)
        save_btn.pack(pady=20)
        
    def google_dork_search(self):
        username = self.username_var.get().strip()
        if not username:
            messagebox.showwarning("Input Error", "Please enter a username to search.")
            return
            
        dork_queries = get_basic_dorks(username)
        
        for query in dork_queries:
            search_url = f"https://www.google.com/search?q={quote(query)}"
            webbrowser.open_new_tab(search_url)
            
        self.status_var.set(f"Opened Google dork searches for '{username}'")
        
    def open_dorking_window(self):
        dork_window = tk.Toplevel(self.root)
        dork_window.title("Advanced Google Dorking")
        dork_window.geometry("600x400")
        dork_window.configure(bg='#f0f2f5')
        
        username = self.username_var.get().strip()
        
        tk.Label(dork_window, text="Advanced Google Dorking", font=('Arial', 14, 'bold'), 
                bg='#f0f2f5').pack(pady=10)
        
        tk.Label(dork_window, text=f"Username: {username if username else 'Not specified'}", 
                font=('Arial', 11), bg='#f0f2f5').pack(pady=5)
        
        dork_frame = tk.Frame(dork_window, bg='#f0f2f5')
        dork_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        dork_queries = get_advanced_dorks(username if username else "username")
        
        dork_canvas = tk.Canvas(dork_frame, bg='#f0f2f5', highlightthickness=0)
        scrollbar = ttk.Scrollbar(dork_frame, orient=tk.VERTICAL, command=dork_canvas.yview)
        scrollable_frame = ttk.Frame(dork_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: dork_canvas.configure(scrollregion=dork_canvas.bbox("all"))
        )
        
        dork_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        dork_canvas.configure(yscrollcommand=scrollbar.set)
        
        for i, (desc, query) in enumerate(dork_queries):
            row_frame = tk.Frame(scrollable_frame, bg='#f0f2f5')
            row_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(row_frame, text=desc, font=('Arial', 9), 
                    bg='#f0f2f5', width=30, anchor='w').pack(side=tk.LEFT, padx=5)
            
            query_label = tk.Label(row_frame, text=query, font=('Arial', 8), 
                                  bg='#e8eaed', relief=tk.GROOVE, bd=1, wraplength=300, justify=tk.LEFT)
            query_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            
            search_btn = tk.Button(row_frame, text="Search", 
                                  command=lambda q=query: webbrowser.open_new_tab(f"https://www.google.com/search?q={quote(q)}"),
                                  font=('Arial', 8), bg='#0f9d58', fg='white',
                                  relief=tk.FLAT, padx=5)
            search_btn.pack(side=tk.RIGHT, padx=5)
        
        dork_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        custom_frame = tk.Frame(dork_window, bg='#f0f2f5')
        custom_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(custom_frame, text="Custom Dork Query:", font=('Arial', 10), 
                bg='#f0f2f5').pack(anchor=tk.W)
        
        custom_query_var = tk.StringVar()
        custom_entry = tk.Entry(custom_frame, textvariable=custom_query_var, font=('Arial', 10), 
                               relief=tk.GROOVE, bd=1)
        custom_entry.pack(fill=tk.X, pady=5)
        if username:
            custom_entry.insert(0, f'"{username}"')
        
        custom_btn = tk.Button(custom_frame, text="Search Custom Query", 
                              command=lambda: webbrowser.open_new_tab(f"https://www.google.com/search?q={quote(custom_query_var.get())}"),
                              font=('Arial', 10), bg='#0f9d58', fg='white',
                              relief=tk.FLAT, padx=10, pady=5)
        custom_btn.pack(pady=5)
        
    def start_search(self):
        username = self.username_var.get().strip()
        if not username:
            messagebox.showwarning("Input Error", "Please enter a username to search.")
            return
            
        selected_platforms = []
        for platform in self.platforms:
            if self.platform_vars[platform['name']].get():
                selected_platforms.append(platform)
                
        if not selected_platforms:
            messagebox.showwarning("Selection Error", "Please select at least one platform to search.")
            return
            
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
            
        self.summary_text.configure(state=tk.NORMAL)
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(tk.END, "Searching... Please wait.")
        self.summary_text.configure(state=tk.DISABLED)
        
        self.progress.configure(maximum=len(selected_platforms), value=0)
        self.progress_label.config(text=f"Searching for '{username}' across {len(selected_platforms)} platforms...")
        self.status_var.set(f"Searching for '{username}'")
        
        threading.Thread(target=self.run_search_thread, args=(username, selected_platforms), daemon=True).start()
        
    def run_search_thread(self, username, platforms):
        delay_time = self.delay_var.get()
        
        def progress_cb(current, total, platform_name):
            self.root.after(0, self.update_progress, current, total, platform_name)
            
        def result_cb(platform, status, url, last_updated):
            self.root.after(0, self.add_result, platform, status, url, last_updated)
            
        def completion_cb(results):
            summary = generate_summary(username, results, self.openai_api_key)
            self.root.after(0, self.complete_search, summary)
            
        logger.info(f"Starting search for {username} on {len(platforms)} platforms.")
        perform_search(
            username=username,
            platforms=platforms,
            session=self.session,
            driver=self.driver,
            delay_time=delay_time,
            progress_callback=progress_cb,
            result_callback=result_cb,
            completion_callback=completion_cb
        )
    
    def add_result(self, platform, status, url, last_updated):
        item_id = self.results_tree.insert('', tk.END, values=(platform, status, url, last_updated))
        
        if status == 'Found':
            self.results_tree.item(item_id, tags=('found',))
        elif status == 'Error':
            self.results_tree.item(item_id, tags=('error',))
            
        self.results_tree.tag_configure('found', background='#d1fae5')
        self.results_tree.tag_configure('error', background='#fee2e2')
        
    def update_progress(self, current, total, platform_name):
        self.progress['value'] = current
        self.progress_label.config(text=f"Checked {current} of {total} platforms... ({platform_name})")
        
    def complete_search(self, summary):
        self.progress['value'] = self.progress['maximum']
        self.progress_label.config(text="Search completed")
        self.status_var.set("Search completed")
        
        self.summary_text.configure(state=tk.NORMAL)
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(tk.END, summary)
        self.summary_text.configure(state=tk.DISABLED)
        
    def open_url(self, event):
        selection = self.results_tree.selection()
        if selection:
            item = selection[0]
            url = self.results_tree.item(item, 'values')[2]
            if url:
                webbrowser.open(url)
                
    def __del__(self):
        if self.driver:
            self.driver.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = SocialSearchEngine(root)
    root.mainloop()