package com.civilcraft.fishing;

import com.civilcraft.fishing.Water.Habitat;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import org.jspecify.annotations.Nullable;

/** The pages of the angler log and what filling them in pays. Each reward is paid once. */
public final class LogRewards {
	/** The page of the log a species is written on. */
	public enum Section {
		RIVER("Rivers and lakes"), SEA("The sea"), WARM("Warm water"), COLD("Cold water"), CAVE("Cave pools"), ODD("Odd catches");

		public final String label;

		Section(String label) {
			this.label = label;
		}

		public static Section of(Fish fish) {
			Set<Habitat> where = fish.habitats();
			if (fish.group == Fish.Group.ODD) {
				return ODD;
			}
			if (where.contains(Habitat.CAVE)) {
				return CAVE;
			}
			if (where.equals(Set.of(Habitat.FROZEN))) {
				return COLD;
			}
			if (where.contains(Habitat.WARM_SEA)) {
				return WARM;
			}
			return where.contains(Habitat.RIVER) || where.contains(Habitat.SWAMP) || where.contains(Habitat.JUNGLE) ? RIVER : SEA;
		}
	}

	/** What a reward asks for: {@code kinds} different species, a whole {@code section}, or {@code trophies} trophy fish. */
	public record Reward(String id, String name, int kinds, @Nullable Section section, int trophies, long coins, int xp, @Nullable String item, int itemCount) {
		public String describe() {
			if (section != null) {
				return "Catch every fish on the " + section.label.toLowerCase(java.util.Locale.ROOT) + " page";
			}
			return trophies > 0 ? "Land " + trophies + " trophy fish" : "Log " + kinds + " different fish";
		}
	}

	private static final List<Reward> ALL = new ArrayList<>();

	static {
		for (int[] step : new int[][] {{5, 500, 150}, {10, 1_500, 400}, {20, 5_000, 1_200}, {30, 15_000, 3_000}, {40, 40_000, 8_000}}) {
			ALL.add(new Reward("kinds_" + step[0], step[0] + " kinds", step[0], null, 0, step[1], step[2], null, 0));
		}
		ALL.add(new Reward("kinds_all", "Every kind", FishCatalog.all().size(), null, 0, 100_000, 30_000, null, 0));
		long[] pages = {3_000, 5_000, 2_500, 2_500, 2_500, 20_000};
		for (Section section : Section.values()) {
			ALL.add(new Reward("page_" + section.name().toLowerCase(java.util.Locale.ROOT), section.label, 0, section, 0, pages[section.ordinal()], (int) (pages[section.ordinal()] / 4), null, 0));
		}
		ALL.add(new Reward("trophy_1", "First trophy", 0, null, 1, 2_000, 500, null, 0));
		ALL.add(new Reward("trophy_10", "Ten trophies", 0, null, 10, 10_000, 2_500, null, 0));
		ALL.add(new Reward("trophy_50", "Fifty trophies", 0, null, 50, 50_000, 10_000, null, 0));
	}

	private LogRewards() {
	}

	public static List<Reward> all() {
		return List.copyOf(ALL);
	}

	public static List<Fish> page(Section section) {
		return FishCatalog.all().stream().filter(fish -> Section.of(fish) == section).toList();
	}

	public static int trophies(AnglerBook book) {
		int total = 0;
		for (AnglerBook.Entry entry : book.species.values()) {
			total += entry.trophies;
		}
		return total;
	}

	/** How far along a reward is, as {@code have} of {@code need}. */
	public static int[] progress(AnglerBook book, Reward reward) {
		if (reward.section() != null) {
			List<Fish> page = page(reward.section());
			int have = 0;
			for (Fish fish : page) {
				have += book.caught(fish.id) > 0 ? 1 : 0;
			}
			return new int[] {have, page.size()};
		}
		if (reward.trophies() > 0) {
			return new int[] {Math.min(reward.trophies(), trophies(book)), reward.trophies()};
		}
		return new int[] {Math.min(reward.kinds(), book.kinds()), reward.kinds()};
	}

	public static boolean earned(AnglerBook book, Reward reward) {
		int[] progress = progress(book, reward);
		return progress[0] >= progress[1];
	}

	/** Earned and not yet paid, in the order of the list. */
	public static List<Reward> ready(AnglerBook book) {
		return ALL.stream().filter(reward -> earned(book, reward) && !book.claimed.contains(reward.id())).toList();
	}

	public static long totalCoins() {
		return ALL.stream().mapToLong(Reward::coins).sum();
	}
}
