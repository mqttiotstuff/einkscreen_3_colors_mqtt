# make         STL files and pictures
# make pictures   numbered pictures, dimensions and cuts (draw.py)
# make check   no collision between the parts, or with the electronics once in place
#              and while the ESP32 board is dropped in
# make check OPTS='-D pin_room=7'   the same with other values
# A warning stops the build: OpenSCAD would otherwise export an incomplete part
OPENSCAD ?= openscad --hardwarnings

STL = stl/front.stl stl/back.stl stl/esp_test.stl
IMG = images/assembly.png images/usb_side.png images/exploded.png images/inside.png images/front_inside.png
SHOT = $(OPENSCAD) --imgsize=1400,1000 --viewall --autocenter --colorscheme=Tomorrow

all: $(STL) $(IMG)

stl/%.stl: case.scad
	@mkdir -p stl
	$(OPENSCAD) -D 'part="$*"' -o $@ $<

images/assembly.png: case.scad
	@mkdir -p images
	$(SHOT) -D 'part="assembly"' --camera=0,0,0,72,0,25,400 -o $@ $<
images/usb_side.png: case.scad
	@mkdir -p images
	$(SHOT) -D 'part="assembly"' --camera=0,0,0,65,0,-60,400 -o $@ $<
images/exploded.png: case.scad
	@mkdir -p images
	$(SHOT) -D 'part="exploded"' --camera=0,0,0,65,0,40,400 -o $@ $<
images/inside.png: case.scad
	@mkdir -p images
	$(SHOT) -D 'part="inside"' --camera=0,0,0,60,0,-25,400 -o $@ $<
images/front_inside.png: case.scad
	@mkdir -p images
	$(SHOT) -D 'part="front"' --camera=0,0,0,40,0,20,400 -o $@ $<

# OpenSCAD reports an empty object when nothing touches: that is the good result
check:
	@for p in collision insertion overlap; do \
	  out=$$($(OPENSCAD) $(OPTS) -D "part=\"$$p\"" -o check_tmp.stl case.scad 2>&1); \
	  rm -f check_tmp.stl; \
	  if echo "$$out" | grep -q "object is empty"; then echo "$$p: OK"; \
	  else echo "$$p: PROBLEM"; echo "$$out"; exit 1; fi; \
	done

# Numbered pictures, dimensions and cuts of the documentation. Needs Pillow.
pictures: $(STL)
	python3 draw.py

.PHONY: all check pictures
