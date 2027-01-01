#!/bin/sh
# Runs the GUT tests of a Godot project so that they disturb nobody: no window, no sound, low priority, a time limit,
# a save folder of their own, random order with a printed seed.
#
# Copy this file as run_tests.sh beside project.godot, and gut_shuffle_hook.gd into res://test/. Then adapt the two lines below.
TEST_DIR=mygame_test        # save folder during the tests; the tests can check for this name
MINIMUM=1                   # number of tests in the project; fewer found means that a file did not compile
#
#   ./run_tests.sh                                  everything, in a new random order
#   TEST_SEED=123 ./run_tests.sh                    repeat an order
#   TEST_REPEAT=10 ./run_tests.sh                   ten runs, each in another order; stops at the first failure
#   TEST_MIN=0 ./run_tests.sh -gselect=test_save    only some tests; further arguments go to GUT

cd "$(dirname "$0")" || exit 1
GODOT=${GODOT:-godot}
LIMIT=${TEST_TIMEOUT:-300}
command -v timeout >/dev/null && limit="timeout $LIMIT" || limit=""

# Godot has no start option for the save folder, only this file. While it exists, a game started from the editor uses the
# test folder as well.
if [ -e override.cfg ]; then
	echo "override.cfg exists already: another test run, a crashed one, or a file of yours. Look at it first." >&2
	exit 1
fi
trap 'rm -f override.cfg' EXIT
trap 'exit 130' INT TERM HUP
printf '[application]\nconfig/use_custom_user_dir=true\nconfig/custom_user_dir_name="%s"\n' "$TEST_DIR" > override.cfg

# A fresh checkout has to import its assets once, otherwise classes are not found.
[ -d .godot ] || $limit nice "$GODOT" --headless --path . --import >/dev/null 2>&1

run=1
while [ "$run" -le "${TEST_REPEAT:-1}" ]; do
	TEST_MIN=${TEST_MIN:-$MINIMUM} $limit nice "$GODOT" --headless --path . -s addons/gut/gut_cmdln.gd \
		-gdir=res://test -ginclude_subdirs -gexit -gpre_run_script=res://test/gut_shuffle_hook.gd "$@" || exit $?
	run=$((run + 1))
done
