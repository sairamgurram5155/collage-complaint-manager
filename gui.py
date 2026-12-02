"""Tkinter desktop GUI. Uses only Python standard library."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, timedelta
from .constants import CATEGORIES, PRIORITIES, STATUSES
from .reports import ReportService

BG="#F4F6FA"; NAV="#172033"; PANEL="#FFFFFF"; TEXT="#172033"; MUTED="#718096"; ACCENT="#4F7CFF"; GREEN="#159A72"; ORANGE="#D97706"; RED="#D9485F"

class ComplaintApp:
    def __init__(self, root, manager):
        self.root=root; self.manager=manager; self.reports=ReportService(manager)
        root.title("College Complaint Manager")
        root.geometry("1220x780"); root.minsize(980,650); root.configure(bg=BG)
        self.style=ttk.Style()
        try: self.style.theme_use("clam")
        except tk.TclError: pass
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI",9), background="white", fieldbackground="white")
        self.style.configure("Treeview.Heading", font=("Segoe UI",9,"bold"), background="#E9EEF8")
        self.style.map("Treeview", background=[("selected","#DCE6FF")], foreground=[("selected",TEXT)])
        self.nav=tk.Frame(root,bg=NAV,width=220); self.nav.pack(side="left",fill="y"); self.nav.pack_propagate(False)
        tk.Label(self.nav,text="◈  CAMPUS CARE",bg=NAV,fg="white",font=("Segoe UI",15,"bold")).pack(anchor="w",padx=22,pady=(28,4))
        tk.Label(self.nav,text="COMPLAINT MANAGER",bg=NAV,fg="#9BA8C0",font=("Segoe UI",8,"bold")).pack(anchor="w",padx=24,pady=(0,30))
        self.content=tk.Frame(root,bg=BG); self.content.pack(side="left",fill="both",expand=True)
        for label, fn in [("Overview",self.dashboard),("Complaints",self.complaints),("Register complaint",self.register),("Analytics & reports",self.analytics),("Import / export",self.import_export),("Warnings",self.warning_page)]:
            b=tk.Button(self.nav,text="  "+label,command=fn,anchor="w",bd=0,bg=NAV,fg="#DCE4F4",activebackground="#293751",activeforeground="white",font=("Segoe UI",10),padx=18,pady=13)
            b.pack(fill="x",padx=8,pady=2)
        tk.Label(self.nav,text="LOCAL • OFFLINE STORAGE",bg=NAV,fg="#8D9AB0",font=("Segoe UI",8)).pack(side="bottom",pady=20)
        self.dashboard()

    def clear(self):
        for w in self.content.winfo_children(): w.destroy()

    def heading(self,title,subtitle=""):
        top=tk.Frame(self.content,bg=BG); top.pack(fill="x",padx=30,pady=(25,16))
        tk.Label(top,text=title,bg=BG,fg=TEXT,font=("Segoe UI",21,"bold")).pack(anchor="w")
        if subtitle: tk.Label(top,text=subtitle,bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",pady=(4,0))

    def card(self,parent,label,value,color):
        box=tk.Frame(parent,bg=PANEL,highlightbackground="#E6EAF1",highlightthickness=1)
        tk.Label(box,text=label.upper(),bg=PANEL,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w",padx=16,pady=(15,4))
        tk.Label(box,text=str(value),bg=PANEL,fg=color,font=("Segoe UI",24,"bold")).pack(anchor="w",padx=16,pady=(0,14))
        return box

    def dashboard(self):
        self.clear(); self.heading("Overview","A clear view of campus concerns and resolution progress.")
        s=self.manager.summary()
        cards=tk.Frame(self.content,bg=BG); cards.pack(fill="x",padx=30)
        for i,(label,val,col) in enumerate([("Total complaints",s["total"],ACCENT),("Open complaints",s["open"],ORANGE),("Resolved",s["status_counts"]["Resolved"],GREEN),("Resolution rate",f'{s["resolution_rate"]}%',TEXT)]):
            c=self.card(cards,label,val,col); c.grid(row=0,column=i,sticky="nsew",padx=(0 if i==0 else 10,0),pady=4); cards.grid_columnconfigure(i,weight=1)
        lower=tk.Frame(self.content,bg=BG); lower.pack(fill="both",expand=True,padx=30,pady=20)
        left=tk.Frame(lower,bg=PANEL,highlightbackground="#E6EAF1",highlightthickness=1); left.pack(side="left",fill="both",expand=True,padx=(0,10))
        tk.Label(left,text="STATUS DISTRIBUTION",bg=PANEL,fg=TEXT,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=18,pady=16)
        total=max(1,s["total"])
        for status,count in s["status_counts"].items():
            line=tk.Frame(left,bg=PANEL); line.pack(fill="x",padx=18,pady=8)
            tk.Label(line,text=status,width=14,anchor="w",bg=PANEL,fg=MUTED,font=("Segoe UI",9)).pack(side="left")
            bar=tk.Canvas(line,height=13,bg="#EDF1F7",highlightthickness=0); bar.pack(side="left",fill="x",expand=True,padx=8)
            bar.update_idletasks(); bar.create_rectangle(0,0,max(2,bar.winfo_width()*count/total),13,fill=ACCENT if status=="Resolved" else ORANGE,outline="")
            tk.Label(line,text=str(count),bg=PANEL,fg=TEXT,width=4).pack(side="right")
        right=tk.Frame(lower,bg=PANEL,highlightbackground="#E6EAF1",highlightthickness=1,width=300); right.pack(side="right",fill="y")
        tk.Label(right,text="ATTENTION NEEDED",bg=PANEL,fg=TEXT,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=16,pady=16)
        warnings=self.manager.warnings()
        if not warnings: tk.Label(right,text="No active warning flags.",bg=PANEL,fg=GREEN).pack(anchor="w",padx=16)
        for w in warnings[:7]:
            tk.Label(right,text="• "+w["message"],bg=PANEL,fg=RED if w["type"] in ("Overdue","Critical") else ORANGE,wraplength=250,justify="left",font=("Segoe UI",8)).pack(anchor="w",padx=16,pady=5)

    def make_table(self,parent,rows):
        cols=("complaint_id","student_name","category","priority","status","deadline")
        tree=ttk.Treeview(parent,columns=cols,show="headings",height=15)
        labels=("Complaint ID","Student","Category","Priority","Status","Deadline")
        widths=(115,150,135,85,110,100)
        for c,l,w in zip(cols,labels,widths): tree.heading(c,text=l); tree.column(c,width=w,anchor="w")
        for r in rows: tree.insert("","end",iid=r["complaint_id"],values=tuple(r[c] for c in cols))
        tree.pack(fill="both",expand=True)
        return tree

    def complaints(self):
        self.clear(); self.heading("Complaints","Search, filter and manage complaint records.")
        filters=tk.Frame(self.content,bg=BG); filters.pack(fill="x",padx=30,pady=(0,12))
        keyword=tk.StringVar(); cat=tk.StringVar(value="All"); status=tk.StringVar(value="All"); priority=tk.StringVar(value="All")
        tk.Entry(filters,textvariable=keyword,width=24,font=("Segoe UI",10)).pack(side="left",ipady=7,padx=(0,8))
        for var,vals in [(cat,["All"]+CATEGORIES),(status,["All"]+STATUSES),(priority,["All"]+PRIORITIES)]:
            ttk.Combobox(filters,textvariable=var,values=vals,state="readonly",width=15).pack(side="left",padx=5)
        holder=tk.Frame(self.content,bg=BG); holder.pack(fill="both",expand=True,padx=30)
        tree=self.make_table(holder,self.manager.search())
        def refresh(*_):
            rows=self.manager.search(keyword.get(),cat.get(),status.get(),priority.get())
            tree.delete(*tree.get_children())
            for r in rows: tree.insert("","end",iid=r["complaint_id"],values=tuple(r[c] for c in ("complaint_id","student_name","category","priority","status","deadline")))
        tk.Button(filters,text="Search",command=refresh,bg=ACCENT,fg="white",bd=0,padx=16,pady=8).pack(side="left",padx=8)
        actions=tk.Frame(self.content,bg=BG); actions.pack(fill="x",padx=30,pady=12)
        def selected():
            sel=tree.selection()
            if not sel: messagebox.showinfo("Select complaint","Choose a complaint row first."); return None
            return sel[0]
        def update_status():
            cid=selected()
            if not cid:return
            win=tk.Toplevel(self.root); win.title("Update complaint status"); win.configure(bg=BG); win.geometry("360x240")
            tk.Label(win,text=cid,bg=BG,font=("Segoe UI",12,"bold")).pack(pady=12)
            v=tk.StringVar(value=self.manager.get(cid)["status"])
            ttk.Combobox(win,textvariable=v,values=STATUSES,state="readonly").pack(pady=8)
            note=tk.Entry(win,width=38); note.pack(pady=8); note.insert(0,self.manager.get(cid)["resolution_notes"])
            def save():
                try: self.manager.update_status(cid,v.get(),note.get()); self.reports.audit("STATUS",cid,v.get()); win.destroy(); self.complaints()
                except Exception as e: messagebox.showerror("Validation error",str(e))
            tk.Button(win,text="Save status",command=save,bg=ACCENT,fg="white",bd=0,padx=18,pady=8).pack(pady=10)
        def delete():
            cid=selected()
            if cid and messagebox.askyesno("Confirm deletion",f"Delete {cid}? This cannot be undone."):
                self.manager.delete(cid); self.reports.audit("DELETE",cid); self.complaints()
        tk.Button(actions,text="Update status",command=update_status,bg=ACCENT,fg="white",bd=0,padx=16,pady=9).pack(side="left",padx=(0,8))
        tk.Button(actions,text="Delete selected",command=delete,bg="#FCE8EC",fg=RED,bd=0,padx=16,pady=9).pack(side="left")

    def register(self):
        self.clear(); self.heading("Register complaint","Enter the details below. Required fields are validated before saving.")
        form=tk.Frame(self.content,bg=PANEL,highlightbackground="#E6EAF1",highlightthickness=1); form.pack(fill="both",expand=True,padx=30,pady=(0,24))
        form.grid_columnconfigure(1,weight=1); form.grid_columnconfigure(3,weight=1)
        vars={}
        fields=[("Student name","student_name"),("Roll number","roll_number"),("Department","department")]
        for idx,(label,key) in enumerate(fields):
            r=idx//2; c=(idx%2)*2
            tk.Label(form,text=label,bg=PANEL,fg=MUTED).grid(row=r*2,column=c,sticky="w",padx=18,pady=(18,4))
            v=tk.StringVar(); vars[key]=v; tk.Entry(form,textvariable=v,font=("Segoe UI",10)).grid(row=r*2+1,column=c,columnspan=2,sticky="ew",padx=18,ipady=7)
        for label,key,values,default in [("Category","category",CATEGORIES,CATEGORIES[0]),("Priority","priority",PRIORITIES,"Medium")]:
            r=4 if key=="category" else 4; c=0 if key=="category" else 2
            tk.Label(form,text=label,bg=PANEL,fg=MUTED).grid(row=r,column=c,sticky="w",padx=18,pady=(15,4))
            v=tk.StringVar(value=default); vars[key]=v
            ttk.Combobox(form,textvariable=v,values=values,state="readonly").grid(row=r+1,column=c,columnspan=2,sticky="ew",padx=18,ipady=5)
        tk.Label(form,text="Deadline (YYYY-MM-DD)",bg=PANEL,fg=MUTED).grid(row=6,column=0,sticky="w",padx=18,pady=(15,4))
        vars["deadline"]=tk.StringVar(value=(date.today()+timedelta(days=7)).isoformat())
        tk.Entry(form,textvariable=vars["deadline"]).grid(row=7,column=0,columnspan=2,sticky="ew",padx=18,ipady=7)
        tk.Label(form,text="Description (10–1000 characters)",bg=PANEL,fg=MUTED).grid(row=8,column=0,columnspan=4,sticky="w",padx=18,pady=(15,4))
        desc=tk.Text(form,height=5,font=("Segoe UI",10),wrap="word"); desc.grid(row=9,column=0,columnspan=4,sticky="ew",padx=18,pady=(0,15))
        def submit():
            data={k:v.get() for k,v in vars.items()}; data["description"]=desc.get("1.0","end").strip()
            try:
                row=self.manager.add(data); self.reports.audit("CREATE",row["complaint_id"])
                messagebox.showinfo("Complaint registered",f"Saved successfully. Your complaint ID is {row['complaint_id']}.")
                self.complaints()
            except Exception as e: messagebox.showerror("Please check the details",str(e))
        tk.Button(form,text="Submit complaint",command=submit,bg=ACCENT,fg="white",bd=0,padx=22,pady=11,font=("Segoe UI",10,"bold")).grid(row=10,column=0,sticky="w",padx=18,pady=15)

    def analytics(self):
        self.clear(); self.heading("Analytics & reports","Executive summary and category trends.")
        s=self.manager.summary()
        cards=tk.Frame(self.content,bg=BG); cards.pack(fill="x",padx=30)
        for i,(l,v,c) in enumerate([("Total",s["total"],ACCENT),("Resolution rate",f'{s["resolution_rate"]}%',GREEN),("Avg. resolution days",s["average_resolution_days"],TEXT),("Warning flags",s["warnings"],ORANGE)]):
            self.card(cards,l,v,c).grid(row=0,column=i,sticky="nsew",padx=5); cards.grid_columnconfigure(i,weight=1)
        panel=tk.Frame(self.content,bg=PANEL); panel.pack(fill="both",expand=True,padx=30,pady=20)
        tk.Label(panel,text="CATEGORY-WISE COMPLAINT VOLUME",bg=PANEL,fg=TEXT,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=18,pady=16)
        for cat,count in s["category_counts"].items():
            line=tk.Frame(panel,bg=PANEL); line.pack(fill="x",padx=20,pady=5)
            tk.Label(line,text=cat,width=20,anchor="w",bg=PANEL,fg=MUTED).pack(side="left")
            bar=tk.Canvas(line,height=14,bg="#EDF1F7",highlightthickness=0,width=420); bar.pack(side="left",fill="x",expand=True)
            bar.create_rectangle(0,0,420*count/max(1,s["total"]),14,fill=ACCENT,outline="")
            tk.Label(line,text=str(count),bg=PANEL,width=4).pack(side="right")
        tk.Button(self.content,text="Generate Markdown, TXT and CSV reports",command=self.export_reports,bg=ACCENT,fg="white",bd=0,padx=18,pady=10).pack(anchor="w",padx=30,pady=(0,20))

    def export_reports(self):
        try:
            paths=self.reports.export_all()
            messagebox.showinfo("Reports exported","\\n".join(str(p) for p in paths))
        except OSError as e: messagebox.showerror("Export failed",str(e))

    def import_export(self):
        self.clear(); self.heading("Import / export","Bring in legacy CSV data or export the current dataset.")
        panel=tk.Frame(self.content,bg=PANEL); panel.pack(fill="x",padx=30,pady=5)
        tk.Label(panel,text="BULK CSV IMPORT",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=20,pady=(20,8))
        tk.Label(panel,text="CSV must contain the documented complaint columns. Invalid rows are skipped and listed.",bg=PANEL,fg=MUTED).pack(anchor="w",padx=20)
        def do_import():
            path=filedialog.askopenfilename(filetypes=[("CSV files","*.csv")])
            if not path:return
            rows,read_errors=self.manager.storage.import_csv(path)
            accepted,errors=self.manager.import_records(rows)
            all_errors=read_errors+errors
            messagebox.showinfo("Import result",f"Imported: {len(accepted)}\\nErrors: {len(all_errors)}\\n\\n" + "\\n".join(all_errors[:15]))
            self.dashboard()
        tk.Button(panel,text="Choose CSV and import",command=do_import,bg=ACCENT,fg="white",bd=0,padx=16,pady=9).pack(anchor="w",padx=20,pady=15)
        panel2=tk.Frame(self.content,bg=PANEL); panel2.pack(fill="x",padx=30,pady=15)
        tk.Label(panel2,text="EXPORT DATA",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=20,pady=(20,8))
        tk.Label(panel2,text="Export an executive Markdown summary, TXT audit report and CSV dataset.",bg=PANEL,fg=MUTED).pack(anchor="w",padx=20)
        tk.Button(panel2,text="Generate all reports",command=self.export_reports,bg=GREEN,fg="white",bd=0,padx=16,pady=9).pack(anchor="w",padx=20,pady=15)

    def warning_page(self):
        self.clear(); self.heading("Warning indicators","Overdue deadlines, near-due items and critical open complaints.")
        panel=tk.Frame(self.content,bg=PANEL); panel.pack(fill="both",expand=True,padx=30,pady=5)
        warnings=self.manager.warnings()
        if not warnings: tk.Label(panel,text="No active warning flags.",bg=PANEL,fg=GREEN,font=("Segoe UI",12)).pack(anchor="w",padx=20,pady=20)
        for w in warnings:
            tk.Label(panel,text=f"{w['type']}  •  {w['message']}",bg=PANEL,fg=RED if w["type"] in ("Overdue","Critical") else ORANGE,anchor="w",font=("Segoe UI",9)).pack(fill="x",padx=20,pady=8)

def run_gui(manager):
    root=tk.Tk(); ComplaintApp(root,manager); root.mainloop()
