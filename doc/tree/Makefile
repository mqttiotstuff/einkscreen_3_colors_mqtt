# make         STL files and pictures of the tree-shaped case
# make check   no collision between the parts, the electronics and the cable
# make check OPTS='-D pin_room=7'   the same for soldered wires
OPENSCAD ?= openscad

SRC = tree.scad ../support/case.scad
STL = stl/front.stl stl/back.stl stl/base.stl
IMG = images/assembly.png images/rear.png images/exploded.png images/inside.png
SHOT = $(OPENSCAD) --imgsize=1200,1200 --colorscheme=Tomorrow
CAMERA_assembly = 46,16,-64,80,0,18,560
CAMERA_rear = 46,20,-64,74,0,205,560
CAMERA_exploded = 46,12,-80,70,0,50,860
CAMERA_inside = 46,20,-64,78,0,-15,520

all: $(STL) $(IMG)

stl/%.stl: $(SRC)
	@mkdir -p stl
	$(OPENSCAD) $(OPTS) -D 'tree_part="$*"' -o $@ $<

images/%.png: $(SRC) $(STL)
	@mkdir -p images
	$(SHOT) $(OPTS) -D 'tree_part="$*"' --camera=$(CAMERA_$*) -o $@ $<

# OpenSCAD reports an empty object when nothing touches: that is the good result
check: $(STL)
	@for p in collision electronics insertion overlap; do \
	  out=$$($(OPENSCAD) $(OPTS) -D "tree_part=\"$$p\"" -o check_tmp.stl tree.scad 2>&1); \
	  rm -f check_tmp.stl; \
	  if echo "$$out" | grep -q "object is empty"; then echo "$$p: OK"; \
	  else echo "$$p: PROBLEM"; echo "$$out"; exit 1; fi; \
	done

.PHONY: all check
