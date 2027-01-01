extends GutHookScript
## Pre-run hook for GUT (Godot): runs the test scripts, and the tests inside each script, in random order.
##
## Copy it to res://test/gut_shuffle_hook.gd and start the tests with godot_gut_tests.sh, or directly with
##   godot --headless --path . -s addons/gut/gut_cmdln.gd -gdir=res://test -gexit \
##     -gpre_run_script=res://test/gut_shuffle_hook.gd
## Environment variables:
##   TEST_SEED=<number>   repeat an order
##   TEST_MIN=<number>    fail if fewer tests are found (GUT leaves out scripts that do not compile and still
##                        reports success)
##
## Uses GUT's test collector, which is not a documented interface. Checked with GUT 9.7.1 and Godot 4.8.


func run() -> void:
	var order_seed := _number("TEST_SEED", randi_range(1, 999999))
	print("TEST_SEED=%d" % order_seed)

	# Own generator: the shuffling must not disturb the game's global random numbers.
	var rng := RandomNumberGenerator.new()
	rng.seed = order_seed

	var scripts: Array = gut.get_test_collector().scripts
	_shuffle(scripts, rng)
	var count := 0
	for script in scripts:
		_shuffle(script.tests, rng)
		count += script.tests.size()

	var minimum := _number("TEST_MIN", 0)
	print("TEST_COUNT=%d" % count)
	if count < minimum:
		printerr("Only %d tests found, expected at least %d. Look for parse errors above." % [count, minimum])
		# GUT's own abort() ends with exit code 0, so leave here, before GUT goes on.
		gut.get_tree().quit(1)
		await gut.get_tree().create_timer(60.0).timeout


func _shuffle(list: Array, rng: RandomNumberGenerator) -> void:
	for i in range(list.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var swap = list[i]
		list[i] = list[j]
		list[j] = swap


func _number(variable: String, fallback: int) -> int:
	var text := OS.get_environment(variable)
	return int(text) if text.is_valid_int() else fallback
