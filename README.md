<div align="center">

# ⚡ PROJECT I.R.O.N.

### Integrated Routine Objective Nucleus

**A personal productivity and study management application built with Python.**

*Organise your tasks. Manage your time. Take control of your workflow.*

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge)

</div>

---

## 📌 About

**PROJECT I.R.O.N. (Integrated Routine Objective Nucleus)** is a desktop productivity and study management application designed to help users organise their academic and personal workflows.

Built using Python and PyQt6, the application aims to combine task management, study organisation, scheduling, and productivity tracking into one unified interface.

The long-term vision is to create a personalised productivity environment that makes managing everyday responsibilities simpler and more efficient.

---

## 🎯 Core Objectives

- Organise academic and personal tasks.
- Track deadlines and task completion.
- Manage study sessions and schedules.
- Monitor productivity through analytics.
- Provide a clean, responsive desktop interface.
- Eventually integrate AI-powered assistance.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| PyQt6 | Graphical User Interface |
| SQLite3 | Local database management |
| Matplotlib | Data visualisation and analytics |

### Why SQLite?

PROJECT IRON uses SQLite for local data storage.

Since SQLite is integrated into Python through the built-in `sqlite3` module, no separate database server is required.

It provides persistent storage for tasks and other application data.

---

## 🖥️ Application Architecture

The interface is designed around three primary sections:

### 1. Navigation Sidebar
Provides access to the application's different modules.

Planned sections:
- Dashboard
- Subjects
- Timetable
- Study Sessions
- Analytics
- Notepad
- AI Asian Dad (I thought that it would be funny)

### 2. Main Workspace
The central area of the application.

Planned functionality:
- Productivity dashboard
- Study statistics
- Subject organisation
- Study session overview
- Visual analytics

### 3. Task Management Panel
A dedicated area for managing everyday tasks.

Planned functionality:
- Add new tasks
- Specify deadlines
- Categorise tasks
- Mark tasks as completed
- Store tasks persistently using SQLite
- Dynamically refresh the task list

---

## 🎨 Interface Design

PROJECT IRON follows a dark-themed interface designed for comfortable use.

| Component | Colour |
|---|---|
| Sidebar | `#171923` |
| Main Workspace | `#202330` |
| Right Panel | `#171923` |
| Primary Accent | `#06B6D4` |
| Hover Accent | `#22D3EE` |

The application also uses the custom **Stark** font to establish its visual identity.

---

## ⚙️ Installation

### Prerequisites

- Python 3.10 or later
- pip
- Windows (current development environment)

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
```

### 2. Navigate to the project directory

```bash
cd PROJECT-IRON
```

### 3. Install dependencies

```bash
pip install PyQt6 matplotlib
```

SQLite3 is included with Python and does not require a separate installation.

### 4. Run the application

```bash
python main.py
```

</div>