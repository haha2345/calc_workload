import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# ================= 核心计算逻辑 =================
class WorkloadModel:
    def __init__(self):
        # 预置课程数据 (来源于人才培养方案表9)
        self.default_courses = {
            "人工智能导论": 32, "Web前端技术基础": 48, "程序设计基础": 48, "计算机网路基础": 48,
            "数字媒体技术基础": 48, "虚拟现实技术基础": 48, "面向对象程序设计": 48, "Linux操作系统": 48,
            "数据库技术": 48, "数据结构": 48, "人工智能数据服务": 48, "大数据技术基础": 48,
            "Hadoop系统应用": 48, "软件测试技术": 48, "图形图像处理技术": 48, "界面交互技术": 48,
            "视听语言基础与应用": 48, "三维建模基础": 48, "影视剪辑与特效技术": 48, "智能数据处理技术": 32,
            "机器学习应用开发": 32, "数据可视化技术与应用": 32, "人工智能应用综合实训": 40, "数据采集技术": 32,
            "非结构化数据库": 32, "Web前端高级开发技术": 32, "前端开发技术": 32, "前端开发框架技术": 32,
            "Web前端综合实训": 40, "Linux高级运维": 32, "路由交换技术与应用": 32, "数据库管理技术": 32,
            "软件运维综合实训": 40, "移动端编程语言": 32, "移动端应用开发": 32, "移动端高级开发技术": 32,
            "移动端开发综合实训": 40, "AIGC新媒体策划与运营": 32, "数字摄影摄像技术": 32, "影视后期剪辑技术": 32,
            "微短剧创作综合实训": 40, "AIGC技术应用": 32, "MG动画制作技术": 32, "三维建模技术": 32,
            "AIGC动画制作综合实训": 40, "三维游戏建模技术": 32, "游戏引擎渲染技术": 32, "游戏美术综合实训": 40,
            "工业结构建模": 32, "建筑结构建模": 32, "智能交互技术": 32, "三维模型制作综合实训": 40,
            "思想道德与法治": 48, "毛泽东思想概论": 32, "习思想概论": 48, "形势与政策": 48,
            "大学生心理健康教育": 32, "劳动教育": 48, "大学美育": 32, "军事理论": 36,
            "职业生涯规划": 16, "创新与创业实务": 16, "岗位实习": 280, "毕业设计": 80
        }
        self.db_file = "courses.json"
        self.course_db = self.load_courses()
        self.current_semester_courses = []

    def load_courses(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # 合并预置数据，确保新课程不覆盖
                    for k, v in self.default_courses.items():
                        if k not in data:
                            data[k] = v
                    return data
            except:
                return self.default_courses.copy()
        return self.default_courses.copy()

    def save_courses(self):
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(self.course_db, f, ensure_ascii=False, indent=2)

    def add_custom_course(self, name, hours):
        self.course_db[name] = int(hours)
        self.save_courses()

    def add_to_semester(self, course_data):
        self.current_semester_courses.append(course_data)

    def remove_from_semester(self, index):
        if 0 <= index < len(self.current_semester_courses):
            del self.current_semester_courses[index]

    def get_student_coefficient(self, num):
        if num < 21: return 0.5
        if 21 <= num <= 35: return 0.9
        if 36 <= num <= 50: return 1.0
        if 51 <= num <= 80: return 1.4
        if 81 <= num <= 120: return 1.6
        if 121 <= num <= 200: return 1.8
        return 2.0

    def calculate_all(self):
        results = []
        total_workload = 0
        
        # 1. 识别多头课 (必修/限选, 理论课, 除去课时最多的两门)
        # 假设所有添加的理论课默认参与多头排序（简化操作，因为大多数是专业课）
        # 排除实训课
        theory_courses = []
        for i, c in enumerate(self.current_semester_courses):
            if not c['is_practice_in'] and not c['is_practice_out']:
                theory_courses.append({'index': i, 'hours': c['hours']})
        
        # 按学时降序
        theory_courses.sort(key=lambda x: x['hours'], reverse=True)
        
        # 标记多头
        multi_indices = set()
        if len(theory_courses) >= 3:
            for item in theory_courses[2:]:
                multi_indices.add(item['index'])
        
        # 记录已计算过首开/多头系数的课程名（同一门课多班级只计一次）
        calculated_first_time = set()
        calculated_multi = set()

        for i, c in enumerate(self.current_semester_courses):
            base_hours = c['hours']
            coeffs = []
            
            # A. 人数系数
            k_people = self.get_student_coefficient(c['students'])
            coeffs.append(f"人数({c['students']}人|{k_people})")
            
            # B. 其他系数累计
            k_other = 1.0
            
            # 实训
            if c['is_practice_in']:
                k_other *= 0.8
                coeffs.append("校内实训(0.8)")
            elif c['is_practice_out']:
                k_other *= 1.2
                coeffs.append("校外实训(1.2)")
            
            # 模块课
            if c['is_module']:
                k_other *= 1.2
                coeffs.append("模块课(1.2)")
                
            # 首开课 (去重)
            if c['is_first']:
                if c['name'] not in calculated_first_time:
                    k_other *= 1.2
                    coeffs.append("首开(1.2)")
                    calculated_first_time.add(c['name'])
                else:
                    coeffs.append("首开(重复不计)")
            
            # 多头课 (去重)
            if i in multi_indices:
                if c['name'] not in calculated_multi:
                    k_other *= 1.2
                    coeffs.append("多头(1.2)")
                    calculated_multi.add(c['name'])
                else:
                    coeffs.append("多头(重复不计)")
            
            # 辅讲/助教
            if c['role'] == 'Support':
                k_other *= 0.5
                coeffs.append("辅讲(0.5)")
            elif c['role'] == 'TA':
                k_other *= 0.1
                coeffs.append("助教(0.1)")

            final_score = base_hours * k_people * k_other
            total_workload += final_score
            
            detail_str = f"【{c['name']}】 {base_hours}学时 × {' × '.join(coeffs)} = {final_score:.2f}"
            results.append(detail_str)
            
        return results, total_workload

# ================= 界面 GUI =================
class WorkloadApp:
    def __init__(self, root):
        self.root = root
        self.root.title("信息学院教学工作量计算器 (2025版)")
        self.root.geometry("900x650")
        self.model = WorkloadModel()

        # 样式
        style = ttk.Style()
        style.configure("Bold.TLabel", font=("Microsoft YaHei", 10, "bold"))
        style.configure("Big.TLabel", font=("Microsoft YaHei", 12, "bold"), foreground="blue")

        # --- 顶部：添加课程区域 ---
        frame_input = ttk.LabelFrame(root, text="添加本学期课程", padding=10)
        frame_input.pack(fill="x", padx=10, pady=5)

        # 第一行：选择课程、人数
        f1 = ttk.Frame(frame_input)
        f1.pack(fill="x", pady=5)
        
        ttk.Label(f1, text="选择课程:").pack(side="left")
        self.course_var = tk.StringVar()
        self.cb_course = ttk.Combobox(f1, textvariable=self.course_var, width=30)
        self.update_course_list()
        self.cb_course.pack(side="left", padx=5)
        
        ttk.Label(f1, text="班级人数:").pack(side="left", padx=5)
        self.entry_students = ttk.Entry(f1, width=10)
        self.entry_students.pack(side="left")
        self.entry_students.insert(0, "40")

        # 第二行：属性勾选
        f2 = ttk.Frame(frame_input)
        f2.pack(fill="x", pady=5)
        
        self.var_first = tk.BooleanVar()
        ttk.Checkbutton(f2, text="首开课 (系数1.2)", variable=self.var_first).pack(side="left", padx=10)
        
        self.var_module = tk.BooleanVar()
        ttk.Checkbutton(f2, text="模块课 (系数1.2)", variable=self.var_module).pack(side="left", padx=10)
        
        ttk.Label(f2, text="课程类型:").pack(side="left", padx=10)
        self.type_var = tk.StringVar(value="Theory")
        ttk.Radiobutton(f2, text="理论/普通", variable=self.type_var, value="Theory").pack(side="left")
        ttk.Radiobutton(f2, text="校内实训(0.8)", variable=self.type_var, value="In").pack(side="left")
        ttk.Radiobutton(f2, text="校外实训(1.2)", variable=self.type_var, value="Out").pack(side="left")
        
        ttk.Label(f2, text="角色:").pack(side="left", padx=10)
        self.role_var = tk.StringVar(value="Main")
        ttk.Radiobutton(f2, text="主讲", variable=self.role_var, value="Main").pack(side="left")
        ttk.Radiobutton(f2, text="辅讲(0.5)", variable=self.role_var, value="Support").pack(side="left")

        # 按钮
        btn_add = ttk.Button(f2, text="加入计算列表", command=self.add_course_action)
        btn_add.pack(side="right", padx=10)

        # --- 中部：新课程管理 ---
        frame_manage = ttk.LabelFrame(root, text="课程库管理 (如果没有上面的课，在此添加)", padding=5)
        frame_manage.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(frame_manage, text="课程名称:").pack(side="left")
        self.entry_new_name = ttk.Entry(frame_manage, width=20)
        self.entry_new_name.pack(side="left", padx=5)
        
        ttk.Label(frame_manage, text="计划学时:").pack(side="left")
        self.entry_new_hours = ttk.Entry(frame_manage, width=10)
        self.entry_new_hours.pack(side="left", padx=5)
        
        ttk.Button(frame_manage, text="保存到课程库", command=self.save_new_course).pack(side="left", padx=10)

        # --- 下部：结果显示 ---
        frame_result = ttk.LabelFrame(root, text="计算结果", padding=10)
        frame_result.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 列表框
        self.tree = ttk.Treeview(frame_result, columns=("detail"), show="headings", height=10)
        self.tree.heading("detail", text="课程工作量明细")
        self.tree.column("detail", width=700)
        self.tree.pack(side="left", fill="both", expand=True)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(frame_result, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # 操作按钮区
        frame_btns = ttk.Frame(frame_result)
        frame_btns.pack(side="right", fill="y", padx=5)
        ttk.Button(frame_btns, text="删除选中", command=self.delete_selected).pack(pady=5)
        ttk.Button(frame_btns, text="清空所有", command=self.clear_all).pack(pady=5)

        # 总计
        self.lbl_total = ttk.Label(root, text="本学期总工作量: 0 学时", style="Big.TLabel")
        self.lbl_total.pack(pady=10)
        
        # 绑定双击删除
        self.tree.bind("<Double-1>", lambda e: self.delete_selected())

    def update_course_list(self):
        courses = sorted(list(self.model.course_db.keys()))
        self.cb_course['values'] = courses
        if courses:
            self.cb_course.current(0)

    def save_new_course(self):
        name = self.entry_new_name.get().strip()
        hours = self.entry_new_hours.get().strip()
        if not name or not hours.isdigit():
            messagebox.showerror("错误", "请输入有效的课程名和学时(数字)")
            return
        self.model.add_custom_course(name, hours)
        self.update_course_list()
        self.course_var.set(name)
        self.entry_new_name.delete(0, tk.END)
        self.entry_new_hours.delete(0, tk.END)
        messagebox.showinfo("成功", f"课程 {name} 已保存")

    def add_course_action(self):
        name = self.course_var.get()
        if not name: return
        
        try:
            num = int(self.entry_students.get())
        except ValueError:
            messagebox.showerror("错误", "班级人数必须是整数")
            return

        # 获取课程基础学时
        hours = self.model.course_db.get(name, 0)
        
        course_data = {
            'name': name,
            'hours': hours,
            'students': num,
            'is_first': self.var_first.get(),
            'is_module': self.var_module.get(),
            'is_practice_in': self.type_var.get() == "In",
            'is_practice_out': self.type_var.get() == "Out",
            'role': self.role_var.get()
        }
        
        self.model.add_to_semester(course_data)
        self.refresh_calculation()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected: return
        # Treeview index check is tricky, relying on recalculation
        # 这里简单处理：重置所有，不支持单独删除（因为多头课逻辑牵一发如动全身）
        # 为了支持删除，需要获取index
        # 简化：重新渲染整个list，因为index对应
        idx = self.tree.index(selected[0])
        self.model.remove_from_semester(idx)
        self.refresh_calculation()

    def clear_all(self):
        self.model.current_semester_courses = []
        self.refresh_calculation()

    def refresh_calculation(self):
        # 清空列表
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        details, total = self.model.calculate_all()
        
        for d in details:
            self.tree.insert("", "end", values=(d,))
            
        self.lbl_total.config(text=f"本学期总工作量: {total:.2f} 学时")

if __name__ == "__main__":
    root = tk.Tk()
    app = WorkloadApp(root)
    root.mainloop()