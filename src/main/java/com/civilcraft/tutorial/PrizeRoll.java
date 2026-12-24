package com.civilcraft.tutorial;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import org.jspecify.annotations.Nullable;

/** The one thing the tutorial's auction house lets a player buy, and the lots standing beside it. */
final class PrizeRoll {
	enum Kind {
		WEAPON,
		TOOL,
		ARMOUR
	}

	/** An item of about diamond strength. */
	record Prize(String id, Kind kind, String name) {
	}

	/** One thing for sale in the practice auction house. */
	record Lot(String id, String name, int price, boolean prize) {
	}

	static final List<Prize> POOL = List.of(
		new Prize("minecraft:diamond_sword", Kind.WEAPON, "Diamond Sword"),
		new Prize("minecraft:diamond_axe", Kind.WEAPON, "Diamond Axe"),
		new Prize("minecraft:diamond_pickaxe", Kind.TOOL, "Diamond Pickaxe"),
		new Prize("minecraft:diamond_shovel", Kind.TOOL, "Diamond Shovel"),
		new Prize("minecraft:diamond_hoe", Kind.TOOL, "Diamond Hoe"),
		new Prize("minecraft:diamond_helmet", Kind.ARMOUR, "Diamond Helmet"),
		new Prize("minecraft:diamond_chestplate", Kind.ARMOUR, "Diamond Chestplate"),
		new Prize("minecraft:diamond_leggings", Kind.ARMOUR, "Diamond Leggings"),
		new Prize("minecraft:diamond_boots", Kind.ARMOUR, "Diamond Boots"));

	/** Lots nobody can afford with the practice coins. They are there so the list looks like a real one. */
	private static final List<Lot> DEAR = List.of(
		new Lot("minecraft:diamond_block", "Diamond Block", 2400, false),
		new Lot("minecraft:enchanted_golden_apple", "Enchanted Golden Apple", 1800, false),
		new Lot("minecraft:netherite_ingot", "Netherite Ingot", 3500, false),
		new Lot("minecraft:totem_of_undying", "Totem of Undying", 1500, false));

	private PrizeRoll() {
	}

	/** A kind is picked first so that a weapon, a tool and a piece of armour are each as likely as the others. */
	static Prize roll(Random random) {
		Kind kind = Kind.values()[random.nextInt(Kind.values().length)];
		List<Prize> of = POOL.stream().filter(prize -> prize.kind() == kind).toList();
		return of.get(random.nextInt(of.size()));
	}

	static @Nullable Prize byId(String id) {
		for (Prize prize : POOL) {
			if (prize.id().equals(id)) {
				return prize;
			}
		}
		return null;
	}

	/** The prize among the dear lots, in an order that changes with the roll. */
	static List<Lot> lots(Prize prize, Random random) {
		List<Lot> lots = new ArrayList<>(DEAR);
		lots.add(new Lot(prize.id(), prize.name(), TutorialPurse.PRIZE_PRICE, true));
		Collections.shuffle(lots, random);
		return lots;
	}
}
