import sys
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import calendar
from datetime import datetime
import json
import os
import csv

class MonthlyWorkCalendar:
    def __init__(self, root):
        self.root = root
        self.root.title("月度工作记录与计算器")
        self.root.geometry("1400x900")  # 增大窗口尺寸
        self.root.minsize(1200, 800)    # 设置最小尺寸，避免过小
        
        # 工作类型配置
        self.job_types = {
            "GA": 1150,
            "TA": 1500,
            "KCG": 3350,
            "PPT": 1150
        }
        self.job_list = list(self.job_types.keys())
        
        # 存储每日工作记录
        self.records = {}
        # 复制粘贴剪贴板记录
        self.clipboard_records = []
        # 数据文件路径
        self.data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work_data.json")
        
        # 当前年月
        self.current_year = datetime.today().year
        self.current_month = datetime.today().month
        self.year_var = tk.StringVar(value=str(self.current_year))
        self.month_var = tk.StringVar(value=str(self.current_month))
        
        # 初始化界面
        self.init_ui()
        # 尝试加载本地数据并刷新日历
        try:
            self.load_data()
        except Exception:
            pass
        self.load_calendar()
        
    def init_ui(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('Header.TFrame', background='#ffffff')
        style.configure('Panel.TFrame', background='#edf2f7')
        style.configure('Calendar.TFrame', background='#edf2f7')
        style.configure('Cell.TFrame', background='#ffffff', borderwidth=1, relief='solid')
        style.configure('Accent.TButton', foreground='#ffffff', background='#3a7bd5')
        style.map('Accent.TButton', background=[('active', '#2f69b0')])
        style.configure('Title.TLabel', background='#ffffff', foreground='#1f3954', font=('Arial', 16, 'bold'))
        style.configure('SubTitle.TLabel', background='#ffffff', foreground='#5a6f82', font=('Arial', 10))
        style.configure('Desc.TLabel', background='#edf2f7', foreground='#333333', font=('Arial', 10))
        style.configure('Weekday.TLabel', background='#d8e5f3', foreground='#1f3c5a', font=('Arial', 10, 'bold'))
        style.configure('Date.TLabel', background='#3a7bd5', foreground='#ffffff', font=('Arial', 10, 'bold'))
        style.configure('Result.TFrame', background='#ffffff')

        self.root.configure(background='#e8edf3')

        top_frame = ttk.Frame(self.root, style='Header.TFrame', padding=12)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(top_frame, text='月度工作日历', style='Title.TLabel').pack(anchor='w')
        ttk.Label(top_frame, text='记录每日工时，支持复制到其他日期', style='SubTitle.TLabel').pack(anchor='w', pady=(2, 10))

        controls_frame = ttk.Frame(self.root, style='Header.TFrame', padding=8)
        controls_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        ttk.Label(controls_frame, text='年份:').grid(row=0, column=0, padx=4, pady=2, sticky='w')
        ttk.Combobox(
            controls_frame, textvariable=self.year_var,
            values=[str(y) for y in range(2020, 2031)], width=6
        ).grid(row=0, column=1, padx=4, pady=2)
        ttk.Label(controls_frame, text='月份:').grid(row=0, column=2, padx=4, pady=2, sticky='w')
        ttk.Combobox(
            controls_frame, textvariable=self.month_var,
            values=[str(m) for m in range(1, 13)], width=4
        ).grid(row=0, column=3, padx=4, pady=2)
        ttk.Button(controls_frame, text='加载月历', command=self.load_calendar, style='Accent.TButton').grid(row=0, column=4, padx=6, pady=2)
        ttk.Button(controls_frame, text='保存数据', command=self.save_data, style='Accent.TButton').grid(row=0, column=5, padx=6, pady=2)
        ttk.Button(controls_frame, text='导出CSV', command=self.export_csv, style='Accent.TButton').grid(row=0, column=6, padx=6, pady=2)
        ttk.Button(controls_frame, text='计算汇总', command=self.calculate_summary, style='Accent.TButton').grid(row=0, column=7, padx=6, pady=2)

        self.desc_frame = ttk.LabelFrame(self.root, text='工作类型与时薪', padding=12)
        self.desc_frame.pack(fill=tk.X, padx=10, pady=10)
        desc_text = '\n'.join([f'{name}: {rate}元/小时' for name, rate in self.job_types.items()])
        self.desc_label = ttk.Label(self.desc_frame, text=desc_text, style='Desc.TLabel')
        self.desc_label.pack(anchor='w')

        calendar_container = ttk.Frame(self.root, style='Panel.TFrame', padding=10)
        calendar_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(calendar_container, orient='vertical')
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas = tk.Canvas(calendar_container, yscrollcommand=scrollbar.set, bg='#edf2f7', highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.canvas.yview)

        self.calendar_frame = ttk.Frame(self.canvas, style='Calendar.TFrame')
        self.canvas_frame_id = self.canvas.create_window((0, 0), window=self.calendar_frame, anchor='nw')

        self.calendar_frame.bind('<Configure>', self._on_frame_configure)
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self._bind_scroll_events()

        self.result_frame = ttk.LabelFrame(self.root, text='汇总结果（按月+按周）', padding=12, style='Result.TFrame')
        self.result_frame.pack(fill=tk.X, padx=10, pady=10)

        self.result_text = tk.Text(
            self.result_frame,
            height=10,
            state=tk.DISABLED,
            bg='#fafbfc',
            relief='flat',
            highlightthickness=0,
            padx=10,
            pady=10,
            font=('Arial', 10)
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

        self.load_calendar()
    
    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_frame_id, width=event.width)
        
    def _bind_scroll_events(self):
        if sys.platform.startswith('win') or sys.platform == 'darwin':
            self.canvas.bind_all('<MouseWheel>', self._on_mousewheel)
        else:
            self.canvas.bind_all('<Button-4>', self._on_mousewheel)
            self.canvas.bind_all('<Button-5>', self._on_mousewheel)

    def _is_descendant(self, widget, parent):
        while widget is not None:
            if widget == parent:
                return True
            widget = widget.master
        return False

    def _on_mousewheel(self, event):
        # 仅当鼠标位于日历区域时滚动
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        if widget is None or not self._is_descendant(widget, self.calendar_frame):
            return

        if sys.platform.startswith('win') or sys.platform == 'darwin':
            delta = -1 * int(event.delta / 120)
        else:
            delta = 1 if event.num == 5 else -1
        self.canvas.yview_scroll(delta, 'units')

    def load_calendar(self):
        # 清空现有日历
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        
        # 获取年月
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            self.current_year = year
            self.current_month = month
        except ValueError:
            messagebox.showerror("错误", "请输入有效的年月")
            return
        
        # 计算星期对应关系
        weekday_of_first_day, days_in_month = calendar.monthrange(year, month)
        adjusted_weekday = (weekday_of_first_day + 1) % 7  # 转换为周日为第一天
        
        # 星期表头
        weekdays = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"]
        for col in range(7):
            header = ttk.Label(
                self.calendar_frame,
                text=weekdays[col],
                style='Weekday.TLabel',
                anchor='center',
                padding=8
            )
            header.grid(row=0, column=col, padx=4, pady=4, sticky="nsew")
        
        # 存储日期输入组件
        self.date_widgets = {}
        
        # 填充日历格子（核心调整：增大格子尺寸，优化布局）
        row = 1
        for day in range(1, days_in_month + 1):
            col = (adjusted_weekday + day - 1) % 7
            
            # 创建日期格子容器（加大尺寸和内边距）
            cell_frame = ttk.Frame(
                self.calendar_frame,
                style='Cell.TFrame',
                padding=(8, 8)
            )
            cell_frame.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            # 配置网格权重，确保内部元素合理分配空间
            for i in range(6):
                cell_frame.grid_rowconfigure(i, weight=1)
            for i in range(3):
                cell_frame.grid_columnconfigure(i, weight=1)

            # 日期标签
            date_label = ttk.Label(
                cell_frame,
                text=f"{day}日",
                style='Date.TLabel',
                anchor='center'
            )
            date_label.grid(row=0, column=0, columnspan=3, padx=2, pady=(0, 6), sticky='ew')
            
            # 工作类型下拉框（加宽，确保内容显示完整）
            job_var = tk.StringVar(value=self.job_list[0])
            job_combo = ttk.Combobox(
                cell_frame, 
                textvariable=job_var, 
                values=self.job_list, 
                width=15  # 加宽下拉框
            )
            job_combo.grid(row=1, column=0, columnspan=3, padx=3, pady=3, sticky="ew")
            
            # 时长输入框（加宽）
            hour_var = tk.StringVar()
            hour_entry = ttk.Entry(cell_frame, textvariable=hour_var, width=10)
            hour_entry.grid(row=2, column=0, padx=3, pady=3, sticky="ew")
            
            # 操作按钮（固定宽度，确保显示完整）
            date_str = f"{year}-{month:02d}-{day:02d}"
            
            # 添加按钮
            add_btn = ttk.Button(
                cell_frame, 
                text="添加", 
                width=8,  # 固定宽度
                command=lambda d=date_str, j=job_var, h=hour_var: self.add_record(d, j, h)
            )
            add_btn.grid(row=2, column=1, padx=3, pady=3, sticky="ew")
            
            # 修改按钮
            modify_btn = ttk.Button(
                cell_frame, 
                text="修改", 
                width=8,
                command=lambda d=date_str: self.modify_record(d)
            )
            modify_btn.grid(row=2, column=2, padx=3, pady=3, sticky="ew")
            
            # 删除按钮
            delete_btn = ttk.Button(
                cell_frame, 
                text="删除", 
                width=15,
                command=lambda d=date_str: self.delete_record(d)
            )
            delete_btn.grid(row=3, column=0, columnspan=3, padx=3, pady=3, sticky="ew")

            # 复制粘贴按钮
            copy_btn = ttk.Button(
                cell_frame,
                text="复制",
                width=8,
                command=lambda d=date_str: self.copy_record(d)
            )
            copy_btn.grid(row=4, column=0, padx=3, pady=2, sticky="ew")

            paste_btn = ttk.Button(
                cell_frame,
                text="粘贴",
                width=8,
                command=lambda d=date_str: self.paste_record(d)
            )
            paste_btn.grid(row=4, column=1, padx=3, pady=2, sticky="ew")

            # 记录显示区域（加大尺寸）
            record_text = tk.Text(
                cell_frame, 
                height=5,  # 增加高度
                width=20,  # 增加宽度
                state=tk.DISABLED, 
                font=("Arial", 9),
                bg='#f7f9fc',
                relief='flat',
                highlightthickness=0
            )
            record_text.grid(row=5, column=0, columnspan=3, padx=3, pady=5, sticky="nsew")
            
            # 存储组件引用
            self.date_widgets[date_str] = {
                "record_text": record_text,
                "job_combo": job_combo
            }
            
            # 初始化记录
            if date_str not in self.records:
                self.records[date_str] = []
            else:
                self.update_record_display(date_str)
            
            # 换行（周六之后换行）
            if col == 6:
                row += 1
        
        # 设置网格权重，确保格子自适应窗口大小
        for r in range(row + 1):
            self.calendar_frame.grid_rowconfigure(r, weight=1)
        for c in range(7):
            self.calendar_frame.grid_columnconfigure(c, weight=1)
    
    # 以下方法保持不变
    def add_record(self, date_str, job_var, hour_var):
        try:
            job_type = job_var.get()
            hours = float(hour_var.get())
            
            if hours <= 0:
                messagebox.showerror("错误", "时长必须大于0")
                return
            
            self.records[date_str].append((job_type, hours))
            self.update_record_display(date_str)
            hour_var.set("")
            self.show_temp_message(f"已添加：{job_type} {hours}小时")
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的时长数字（例如：3.5）")
    
    def modify_record(self, date_str):
        records = self.records.get(date_str, [])
        if not records:
            messagebox.showinfo("提示", "该日期没有记录可修改")
            return
        
        options = [f"{i+1}. {job}: {hours}h" for i, (job, hours) in enumerate(records)]
        options.append("0. 取消")
        
        choice = simpledialog.askstring(
            "修改记录",
            f"请选择要修改的记录（输入序号）：\n" + "\n".join(options),
            parent=self.root
        )
        
        try:
            if choice is None or choice == "0":
                return
            
            index = int(choice) - 1
            if 0 <= index < len(records):
                old_job, old_hour = records[index]
                new_hour_str = simpledialog.askstring(
                    "修改时长",
                    f"当前时长：{old_hour}h\n请输入新时长（小时）：",
                    parent=self.root
                )
                
                if new_hour_str is None:
                    return
                
                new_hour = float(new_hour_str)
                if new_hour <= 0:
                    messagebox.showerror("错误", "时长必须大于0")
                    return
                
                records[index] = (old_job, new_hour)
                self.update_record_display(date_str)
                self.show_temp_message(f"已修改为：{old_job} {new_hour}小时")
            else:
                messagebox.showerror("错误", "请输入有效的序号")
                
        except ValueError:
            messagebox.showerror("错误", "请输入数字")
    
    def delete_record(self, date_str):
        records = self.records.get(date_str, [])
        if not records:
            messagebox.showinfo("提示", "该日期没有记录可删除")
            return
        
        options = [f"{i+1}. {job}: {hours}h" for i, (job, hours) in enumerate(records)]
        options.append("0. 取消")
        
        choice = simpledialog.askstring(
            "删除记录",
            f"请选择要删除的记录（输入序号）：\n" + "\n".join(options),
            parent=self.root
        )
        
        try:
            if choice is None or choice == "0":
                return
            
            index = int(choice) - 1
            if 0 <= index < len(records):
                deleted = records.pop(index)
                self.update_record_display(date_str)
                self.show_temp_message(f"已删除：{deleted[0]} {deleted[1]}小时")
            else:
                messagebox.showerror("错误", "请输入有效的序号")
                
        except ValueError:
            messagebox.showerror("错误", "请输入数字序号")

    def copy_record(self, date_str):
        records = self.records.get(date_str, [])
        if not records:
            messagebox.showinfo("提示", "该日期没有记录可复制")
            return
        self.clipboard_records = [tuple(item) for item in records]
        self.show_temp_message(f"已复制 {date_str} 的记录")

    def paste_record(self, date_str):
        if not self.clipboard_records:
            messagebox.showinfo("提示", "剪贴板中没有可粘贴的记录")
            return

        existing = self.records.get(date_str, [])
        if existing:
            result = messagebox.askyesnocancel(
                "已存在记录",
                "目标日期已有记录，是否追加到该日期？\n选择“否”将覆盖原有记录。"
            )
            if result is None:
                return
            if result:
                self.records[date_str].extend([tuple(item) for item in self.clipboard_records])
            else:
                self.records[date_str] = [tuple(item) for item in self.clipboard_records]
        else:
            self.records[date_str] = [tuple(item) for item in self.clipboard_records]

        self.update_record_display(date_str)
        self.show_temp_message(f"已粘贴到 {date_str}")

    def show_temp_message(self, text):
        msg_window = tk.Toplevel(self.root)
        msg_window.overrideredirect(True)
        x = self.root.winfo_x() + self.root.winfo_width() // 2 - 100
        y = self.root.winfo_y() + self.root.winfo_height() // 2 - 20
        msg_window.geometry(f"200x40+{x}+{y}")
        ttk.Label(msg_window, text=text, background="#e1f5fe", padding=10).pack(fill=tk.BOTH, expand=True)
        msg_window.after(1500, msg_window.destroy)
    
    def update_record_display(self, date_str):
        record_text = self.date_widgets[date_str]["record_text"]
        record_text.config(state=tk.NORMAL)
        record_text.delete(1.0, tk.END)
        
        for i, (job_type, hours) in enumerate(self.records[date_str]):
            record_text.insert(tk.END, f"{i+1}. {job_type}: {hours}h\n")
        
        record_text.config(state=tk.DISABLED)
        record_text.see(tk.END)
    
    def calculate_summary(self):
        total_month_hours = 0.0
        total_month_salary = 0.0
        job_summary = {job: {"hours": 0.0, "salary": 0.0} for job in self.job_types}
        weekly_summary = {}
        
        for date_str in self.records:
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")
                if date.year != self.current_year or date.month != self.current_month:
                    continue
            except:
                continue
            
            week_num = date.isocalendar()[1]
            if week_num not in weekly_summary:
                weekly_summary[week_num] = {"hours": 0.0, "salary": 0.0}
            
            day_hours = 0.0
            day_salary = 0.0
            for job_type, hours in self.records[date_str]:
                rate = self.job_types[job_type]
                salary = hours * rate
                
                day_hours += hours
                day_salary += salary
                total_month_hours += hours
                total_month_salary += salary
                job_summary[job_type]["hours"] += hours
                job_summary[job_type]["salary"] += salary
            
            weekly_summary[week_num]["hours"] += day_hours
            weekly_summary[week_num]["salary"] += day_salary
        
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        self.result_text.insert(tk.END, "===== 按周汇总 =====\n")
        for week in sorted(weekly_summary.keys()):
            hours = weekly_summary[week]["hours"]
            salary = weekly_summary[week]["salary"]
            if hours > 0:
                self.result_text.insert(tk.END, f"第{week}周：总时长 {hours:.1f}h，工资 {salary:.2f}元\n")
        
        self.result_text.insert(tk.END, "\n===== 按工作类型汇总 =====\n")
        for job_type, stats in job_summary.items():
            if stats["hours"] > 0:
                self.result_text.insert(tk.END, f"{job_type}：{stats['hours']:.1f}h，{stats['salary']:.2f}元\n")
        
        self.result_text.insert(tk.END, f"\n===== {self.current_year}年{self.current_month}月总汇总 =====\n")
        self.result_text.insert(tk.END, f"本月总工作时长：{total_month_hours:.1f}小时\n")
        self.result_text.insert(tk.END, f"本月总工资：{total_month_salary:.2f}元\n")
        
        self.result_text.config(state=tk.DISABLED)

    def save_data(self):
        data = {
            "job_types": self.job_types,
            "records": self.records
        }
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("保存成功", f"数据已保存到 {self.data_file}")
        except Exception as e:
            messagebox.showerror("保存失败", str(e))

    def load_data(self):
        if not os.path.exists(self.data_file):
            return
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            jt = data.get('job_types', {})
            # 确保时薪为数字
            self.job_types = {str(k): float(v) for k, v in jt.items()}
            self.job_list = list(self.job_types.keys())

            recs = data.get('records', {})
            self.records = {}
            for k, v in recs.items():
                self.records[k] = [(str(item[0]), float(item[1])) for item in v]

            # 更新说明文本
            desc_text = "\n".join([f"{name}: {rate}元/小时" for name, rate in self.job_types.items()])
            try:
                self.desc_label.config(text=desc_text)
            except Exception:
                pass

        except Exception as e:
            messagebox.showerror("加载失败", str(e))

    def export_csv(self):
        try:
            csv_file = os.path.splitext(self.data_file)[0] + '.csv'
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['日期', '工作类型', '时长(小时)', '时薪', '工资'])
                for date_str in sorted(self.records.keys()):
                    for job_type, hours in self.records[date_str]:
                        rate = self.job_types.get(job_type, '')
                        salary = ''
                        try:
                            salary = float(hours) * float(rate)
                            salary = f"{salary:.2f}"
                        except Exception:
                            salary = ''
                        writer.writerow([date_str, job_type, hours, rate, salary])
            messagebox.showinfo("导出成功", f"已导出到 {csv_file}")
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = MonthlyWorkCalendar(root)
    root.mainloop()
