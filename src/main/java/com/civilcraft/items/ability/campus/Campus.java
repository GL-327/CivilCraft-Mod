package com.civilcraft.items.ability.campus;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.Clicks;
import java.util.List;

/**
 * What the finds of the lab cities have in common: their ids and one place that starts them all. Each large building of a campus keeps one
 * thing that lies nowhere else and is not sold. They are tools for whoever builds, digs, farms and travels and none of them is a weapon.
 */
public final class Campus {
	public static final String CARBON = "carbon_paper";
	public static final String SLIPPERS = "night_slippers";
	public static final String TRAY = "canteen_tray";
	public static final String SCREWDRIVER = "left_handed_screwdriver";
	public static final String WEIGHT = "long_weight";
	public static final String TORCH = "wind_up_torch";
	public static final String CART = "cart_key";
	public static final String CAN = "leaky_can";
	public static final String LISTENS = "stethoscope";
	public static final String RECORDER = "chart_recorder";

	public static final List<String> ALL = List.of(CARBON, SLIPPERS, TRAY, SCREWDRIVER, WEIGHT, TORCH, CART, CAN, LISTENS, RECORDER);

	private static boolean ready;

	private Campus() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		Act.listen();
		Clicks.once(ALL.toArray(String[]::new));
		CarbonPaper.init();
		Slippers.init();
		LongWeight.init();
		WindUpTorch.init();
		LeakyCan.init();
		ChartRecorder.init();
	}

	/** For the things that work by being held or carried. */
	public static boolean carried(AbilityUse use) {
		return false;
	}

	public static boolean copy(AbilityUse use) {
		return CarbonPaper.use(use);
	}

	public static boolean cleanSheet(AbilityUse use) {
		return CarbonPaper.wipe(use);
	}

	public static boolean slide(AbilityUse use) {
		return Tray.sit(use);
	}

	public static boolean turn(AbilityUse use) {
		return Screwdriver.quarter(use);
	}

	public static boolean turnOver(AbilityUse use) {
		return Screwdriver.over(use);
	}

	public static boolean drive(AbilityUse use) {
		return Cart.call(use);
	}

	public static boolean water(AbilityUse use) {
		return LeakyCan.pour(use);
	}

	public static boolean listen(AbilityUse use) {
		return Stethoscope.listen(use);
	}

	public static boolean wayBack(AbilityUse use) {
		return ChartRecorder.show(use);
	}
}
