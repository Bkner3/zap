
# ==========================================
# ZAP - Build System
# ==========================================

APP = zap.py
PYTHON ?= python
REQ_FILE = requirements.txt
NAME = zap

# Detect operating system
ifeq ($(OS),Windows_NT)
    PLATFORM = windows
    EXE = .exe
    ICON = --icon=assets/zap_icon.ico
else
    PLATFORM = linux
    EXE =
    ICON =
endif

# Output
OUTPUT = dist/$(NAME)$(EXE)

# PyInstaller options
PYINSTALLER = --onefile --name $(NAME) $(ICON)

.PHONY: all welcome install compile compile_pyinstaller \
        compile_windows compile_linux pyinstaller_clean

# Default target
all: welcome install compile pyinstaller_clean

# Welcome message
welcome:
	@$(PYTHON) -c "print('\n Welcome to ZAP Build System!\n Platform: $(PLATFORM)\n')"

# Install dependencies
install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r $(REQ_FILE)
	$(PYTHON) -m pip install pyinstaller

# Compile for current platform
compile: compile_pyinstaller

compile_pyinstaller:
	$(PYTHON) -m PyInstaller $(PYINSTALLER) $(APP)

# Explicit platform targets
compile_windows:
	$(MAKE) compile

compile_linux:
	$(MAKE) compile

# Clean build files, keep executable

pyinstaller_clean:
	@echo Cleaning PyInstaller build files...
	@$(PYTHON) -c "import os, shutil; shutil.rmtree('build', ignore_errors=True); [os.remove(f) for f in os.listdir('.') if f.endswith('.spec')]"
	@echo Build files cleaned.
	@echo Executable is located at: $(OUTPUT)
	@echo To run the executable, use: ./$(OUTPUT)
	@echo Thank you for using ZAP Build System!

# Show build information
info:
	@echo Platform: $(PLATFORM)
	@echo Output: $(OUTPUT)
