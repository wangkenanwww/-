import tkinter as tk
from tkinter import ttk, messagebox
import calendar
from datetime import datetime, timedelta

class WeeklyWorkCalendar:
    def __init__(self, root):
        self.root = root
        self.root.title("每周工作记录与计算器")
        self.root.geometry("800x600")
        
        # 工作类型配置（可自定义修改）
        self.job_types = {
            "GA": 1100,
            "TA": 1500,
            "授课":3000,
            "课件": 1100
        }
        self.job_list = list(self.job_types.keys())
        
        # 存储每日工作记录: {日期: [(工作类型, 时长), ...]}
        self.records = {}
        
        # 初始化界面
        self.init_ui()
        
    def init_ui(self):
        # 顶部选择周
        self.week_frame = ttk.Frame(self.root, padding=10)
        self.week_frame.pack(fill=tk.X)
        
        ttk.Label(self.week_frame, text="选择起始日期:").pack(side=tk.LEFT, padx=5)
        
        # 获取当前日期作为默认值
        today = datetime.today()
        self.start_date = today - timedelta(days=today.weekday())  # 本周一
        
        self.date_str = tk.StringVar(value=self.start_date.strftime("%Y-%m-%d"))
        ttk.Entry(self.week_frame, textvariable=self.date_str, width=12).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(self.week_frame, text="加载周历", command=self.load_calendar).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.week_frame, text="计算汇总", command=self.calculate_summary).pack(side=tk.RIGHT, padx=5)
        
        # 工作类型说明
        desc_frame = ttk.LabelFrame(self.root, text="工作类型与时薪", padding=10)
        desc_frame.pack(fill=tk.X, padx=10, pady=5)
        
        desc_text = "\n".join([f"{name}: {rate}元/小时" for name, rate in self.job_types.items()])
        ttk.Label(desc_frame, text=desc_text).pack(anchor=tk.W)
        
        # 日历表格
        self.calendar_frame = ttk.Frame(self.root, padding=10)
        self.calendar_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载当前周日历
        self.load_calendar()
        
        # 汇总结果区域
        self.result_frame = ttk.LabelFrame(self.root, text="周汇总结果", padding=10)
        self.result_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.result_text = tk.Text(self.result_frame, height=6, state=tk.DISABLED)
        self.result_text.pack(fill=tk.X)
        
    def load_calendar(self):
        # 清空现有日历
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        
        # 解析起始日期
        try:
            start_date = datetime.strptime(self.date_str.get(), "%Y-%m-%d")
            # 确保是周一
            if start_date.weekday() != 0:
                start_date = start_date - timedelta(days=start_date.weekday())
                self.date_str.set(start_date.strftime("%Y-%m-%d"))
        except ValueError:
            messagebox.showerror("错误", "日期格式错误，请使用YYYY-MM-DD")
            return
        
        # 创建表头（星期）
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        for col, day in enumerate(weekdays):
            header = ttk.Label(self.calendar_frame, text=day, font=("Arial", 10, "bold"))
            header.grid(row=0, column=col, padx=5, pady=5, sticky="nsew")
        
        # 创建日期和输入区域
        self.entry_widgets = {}  # 存储输入框: {日期: [类型下拉框, 时长输入框, 添加按钮]}
        
        for col in range(7):
            current_date = start_date + timedelta(days=col)
            date_str = current_date.strftime("%Y-%m-%d")
            
            # 日期标签
            date_label = ttk.Label(self.calendar_frame, text=f"{current_date.day}日")
            date_label.grid(row=1, column=col, padx=5, pady=2)
            
            # 工作类型下拉框
            job_var = tk.StringVar(value=self.job_list[0])
            job_combo = ttk.Combobox(self.calendar_frame, textvariable=job_var, values=self.job_list, width=10)
            job_combo.grid(row=2, column=col, padx=5, pady=2)
            
            # 时长输入框
            hour_var = tk.StringVar()
            hour_entry = ttk.Entry(self.calendar_frame, textvariable=hour_var, width=5)
            hour_entry.grid(row=3, column=col, padx=5, pady=2)
            
            # 添加按钮
            add_btn = ttk.Button(
                self.calendar_frame, 
                text="添加", 
                command=lambda d=date_str, j=job_var, h=hour_var: self.add_record(d, j, h)
            )
            add_btn.grid(row=4, column=col, padx=5, pady=2)
            
            # 记录显示区域
            record_text = tk.Text(self.calendar_frame, height=6, width=12, state=tk.DISABLED)
            record_text.grid(row=5, column=col, padx=5, pady=5)
            
            self.entry_widgets[date_str] = {
                "job_combo": job_combo,
                "hour_entry": hour_entry,
                "record_text": record_text
            }
            
            # 初始化记录
            if date_str not in self.records:
                self.records[date_str] = []
            else:
                self.update_record_display(date_str)
        
        # 设置网格权重，使表格可伸缩
        for i in range(6):
            self.calendar_frame.grid_rowconfigure(i, weight=1)
        for i in range(7):
            self.calendar_frame.grid_columnconfigure(i, weight=1)
    
    def add_record(self, date_str, job_var, hour_var):
        try:
            job_type = job_var.get()
            hours = float(hour_var.get())
            
            if hours <= 0:
                messagebox.showerror("错误", "时长必须大于0")
                return
            
            # 保存记录
            self.records[date_str].append((job_type, hours))
            self.update_record_display(date_str)
            
            # 清空输入框
            hour_var.set("")
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的时长数字")
    
    def update_record_display(self, date_str):
        record_text = self.entry_widgets[date_str]["record_text"]
        record_text.config(state=tk.NORMAL)
        record_text.delete(1.0, tk.END)
        
        for job_type, hours in self.records[date_str]:
            record_text.insert(tk.END, f"{job_type}: {hours}h\n")
        
        record_text.config(state=tk.DISABLED)
    
    def calculate_summary(self):
        # 计算每日及每周汇总
        daily_summary = {}
        total_hours = 0.0
        total_salary = 0.0
        job_summary = {job: {"hours": 0.0, "salary": 0.0} for job in self.job_types}
        
        for date_str, records in self.records.items():
            day_hours = 0.0
            day_salary = 0.0
            
            for job_type, hours in records:
                rate = self.job_types[job_type]
                salary = hours * rate
                
                day_hours += hours
                day_salary += salary
                total_hours += hours
                total_salary += salary
                
                job_summary[job_type]["hours"] += hours
                job_summary[job_type]["salary"] += salary
            
            if day_hours > 0:
                daily_summary[date_str] = (day_hours, day_salary)
        
        # 显示结果
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        # 每日汇总
        for date_str, (hours, salary) in daily_summary.items():
            self.result_text.insert(tk.END, f"{date_str}: 总时长 {hours:.1f}h, 工资 {salary:.2f}元\n")
        
        # 工作类型汇总
        self.result_text.insert(tk.END, "\n各工作类型汇总：\n")
        for job_type, stats in job_summary.items():
            if stats["hours"] > 0:
                self.result_text.insert(tk.END, f"{job_type}: {stats['hours']:.1f}h, {stats['salary']:.2f}元\n")
        
        # 周总汇总
        self.result_text.insert(tk.END, f"\n本周总时长：{total_hours:.1f}小时\n")
        self.result_text.insert(tk.END, f"本周总工资：{total_salary:.2f}元\n")
        
        self.result_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = WeeklyWorkCalendar(root)
    root.mainloop()
    1
