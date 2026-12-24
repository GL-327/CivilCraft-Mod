package com.civilcraft.fishing;

/** How long and heavy one catch is, and what that does to its price. Rolls come in as numbers from 0 to 1 so the maths can be tested. */
public final class Sizing {
	/** From this share of the way between a species' smallest and largest, a catch is a trophy. */
	public static final double TROPHY = 0.9;

	/** One catch: length, mass in grams and where it sits between the species' smallest and largest (0 to 1). */
	public record Size(int cm, int grams, double fraction) {
		public boolean trophy() {
			return fraction >= TROPHY;
		}

		public double kg() {
			return grams / 1000.0;
		}
	}

	private Sizing() {
	}

	/**
	 * Most catches are small and the big ones are rare: the share of the range is the roll squared. {@code bonus} (0 to 1, from
	 * tackle and skill) closes that share of the gap to the top. {@code jitter} nudges mass by up to 8% either way.
	 */
	public static Size roll(Fish fish, double roll, double jitter, double bonus) {
		double base = Math.clamp(roll, 0, 1);
		double fraction = Math.clamp(base * base + Math.clamp(bonus, 0, 1) * (1 - base * base), 0, 1);
		int cm = fish.minCm + (int) Math.round((fish.maxCm - fish.minCm) * fraction);
		double ratio = (double) cm / fish.maxCm;
		double kg = Math.max(fish.minKg, fish.maxKg * ratio * ratio * ratio) * (0.92 + 0.16 * Math.clamp(jitter, 0, 1));
		kg = Math.clamp(kg, fish.minKg, fish.maxKg);
		return new Size(cm, (int) Math.round(kg * 1000), fraction);
	}

	/** Half the listed price for the smallest of a species, one and a half times for the largest, and a quarter more for a trophy. */
	public static double valueFactor(Size size) {
		return (0.5 + size.fraction()) * (size.trophy() ? 1.25 : 1);
	}

	public static long value(Fish fish, Size size) {
		return Math.max(1, Math.round(fish.value * valueFactor(size)));
	}

	/** The mass as it reads on a tooltip: grams under a kilo, then kilos with one decimal below ten and none above. */
	public static String mass(int grams) {
		if (grams < 1000) {
			return grams + " g";
		}
		double kg = grams / 1000.0;
		return kg < 10 ? String.format(java.util.Locale.ROOT, "%.1f kg", kg) : Math.round(kg) + " kg";
	}

	/** The length as it reads on a tooltip. */
	public static String length(int cm) {
		return cm >= 100 ? String.format(java.util.Locale.ROOT, "%.2f m", cm / 100.0) : cm + " cm";
	}
}
