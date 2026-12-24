package com.civilcraft.fishing;

import static com.civilcraft.fishing.Fish.Group.BOTTOM;
import static com.civilcraft.fishing.Fish.Group.GLOW;
import static com.civilcraft.fishing.Fish.Group.HUNTER;
import static com.civilcraft.fishing.Fish.Group.ODD;
import static com.civilcraft.fishing.Fish.Group.SHELL;
import static com.civilcraft.fishing.Fish.Group.SHOAL;
import static com.civilcraft.fishing.Water.Habitat.CAVE;
import static com.civilcraft.fishing.Water.Habitat.DEEP_SEA;
import static com.civilcraft.fishing.Water.Habitat.FROZEN;
import static com.civilcraft.fishing.Water.Habitat.JUNGLE;
import static com.civilcraft.fishing.Water.Habitat.RIVER;
import static com.civilcraft.fishing.Water.Habitat.SEA;
import static com.civilcraft.fishing.Water.Habitat.SWAMP;
import static com.civilcraft.fishing.Water.Habitat.WARM_SEA;
import static com.civilcraft.fishing.Water.Hour.DAWN;
import static com.civilcraft.fishing.Water.Hour.DAY;
import static com.civilcraft.fishing.Water.Hour.DUSK;
import static com.civilcraft.fishing.Water.Hour.NIGHT;
import static com.civilcraft.items.Rarity.COMMON;
import static com.civilcraft.items.Rarity.EPIC;
import static com.civilcraft.items.Rarity.LEGENDARY;
import static com.civilcraft.items.Rarity.RARE;
import static com.civilcraft.items.Rarity.UNCOMMON;

import com.civilcraft.fishing.Fish.Group;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.items.Rarity;
import com.civilcraft.world.tunnel.Depth;
import java.util.ArrayList;
import java.util.List;
import org.jspecify.annotations.Nullable;

/**
 * Every catch from the water. The four fish that were always here keep their vanilla items, so recipes and collections still
 * count them. The rest have items of their own and a length and mass on each one caught.
 */
public final class FishCatalog {
	private static final List<Fish> ALL = new ArrayList<>();

	static {
		vanilla("cod", "Cod", "minecraft:cod", SHOAL, COMMON, 120, 30, 90, 0.4, 12, 12).in(SEA, DEEP_SEA, FROZEN);
		vanilla("salmon", "Salmon", "minecraft:salmon", SHOAL, COMMON, 100, 45, 110, 1, 14, 18).in(RIVER, FROZEN, SEA);
		vanilla("pufferfish", "Pufferfish", "minecraft:pufferfish", HUNTER, UNCOMMON, 40, 15, 45, 0.2, 3, 20).in(WARM_SEA);
		vanilla("tropical_fish", "Tropical Fish", "minecraft:tropical_fish", SHOAL, COMMON, 100, 5, 22, 0.01, 0.4, 25).in(WARM_SEA, JUNGLE);

		river();
		sea();
		warm();
		cold();
		cave();
		odd();
	}

	private FishCatalog() {
	}

	private static void river() {
		fish("river_minnow", "River Minnow", SHOAL, COMMON, 130, 5, 11, 0.004, 0.02, 4, "Too small to keep and too many to count.").in(RIVER, SWAMP, JUNGLE);
		fish("perch", "Perch", SHOAL, COMMON, 110, 14, 40, 0.1, 1.6, 9, "Barred green and gold. It bites at anything.").in(RIVER, SWAMP, JUNGLE).at(DAWN, DAY, DUSK);
		fish("carp", "Carp", BOTTOM, COMMON, 90, 30, 95, 0.8, 14, 11, "Slow, old and not bothered.").in(RIVER, SWAMP).depth(2, 99);
		fish("tench", "Tench", BOTTOM, COMMON, 80, 20, 60, 0.2, 4, 10, "Green as the water it sits in.").in(SWAMP, JUNGLE);
		fish("brown_trout", "Brown Trout", HUNTER, UNCOMMON, 50, 22, 80, 0.2, 8, 26, "Spotted like a map of somewhere dry.").in(RIVER, FROZEN).at(DAWN, DAY, DUSK).level(3);
		fish("rainbow_trout", "Rainbow Trout", HUNTER, UNCOMMON, 40, 25, 75, 0.3, 7, 30, "It only seems to come up when it rains.").in(RIVER).likes(Sky.RAIN).level(5);
		fish("catfish", "Catfish", BOTTOM, UNCOMMON, 45, 35, 150, 0.5, 45, 30, "Whiskers first. The rest follows.").in(RIVER, SWAMP, JUNGLE).depth(3, 99).at(DUSK, NIGHT).level(6);
		fish("silt_eel", "Silt Eel", BOTTOM, UNCOMMON, 40, 40, 120, 0.3, 4, 34, "It would rather be mud.").in(SWAMP, RIVER).at(NIGHT).likes(Sky.RAIN).level(8);
		fish("piranha", "Piranha", HUNTER, UNCOMMON, 40, 15, 35, 0.1, 1.5, 28, "Small. It knows. It brings friends.").in(JUNGLE).at(DAWN, DAY).level(10);
		fish("pike", "Pike", HUNTER, RARE, 16, 50, 140, 1, 18, 95, "Long and still, with a mouth too big for its face.").in(RIVER, SWAMP).depth(3, 99).level(12);
		fish("arapaima", "Arapaima", HUNTER, RARE, 12, 120, 300, 10, 150, 350, "Scaled like a roof. It breathes air and holds a grudge.").in(JUNGLE).depth(4, 99).level(20);
		fish("sturgeon", "Sturgeon", BOTTOM, EPIC, 5, 110, 320, 8, 180, 420, "Older than the river it lives in.").in(RIVER).depth(4, 99).level(25);
	}

	private static void sea() {
		fish("herring", "Herring", SHOAL, COMMON, 130, 15, 38, 0.05, 0.7, 6, "Silver, and there are a great many of it.").in(SEA, DEEP_SEA, FROZEN);
		fish("mackerel", "Mackerel", SHOAL, COMMON, 100, 22, 60, 0.2, 3, 10, "Striped on top and pale below. It does not hold still.").in(SEA, DEEP_SEA, WARM_SEA).level(2);
		fish("flounder", "Flounder", BOTTOM, COMMON, 80, 20, 60, 0.2, 4, 12, "Both eyes on one side. It never explained why.").in(SEA, FROZEN).depth(2, 8).at(DAY);
		fish("rock_crab", "Rock Crab", SHELL, COMMON, 70, 9, 24, 0.1, 1.4, 14, "It sidesteps the question.").in(SEA, WARM_SEA, FROZEN).depth(1, 6);
		fish("sea_bass", "Sea Bass", HUNTER, UNCOMMON, 45, 30, 100, 0.5, 12, 30, "Silver and sharp-finned, best at the edges of the day.").in(SEA).at(DAWN, DUSK).level(5);
		fish("ray", "Ray", BOTTOM, UNCOMMON, 35, 40, 180, 1, 90, 36, "A cloak with a tail.").in(SEA, DEEP_SEA).depth(3, 99).at(DAWN, NIGHT).level(7);
		fish("lobster", "Lobster", SHELL, UNCOMMON, 28, 25, 60, 0.5, 9, 48, "Dark blue until it is not.").in(SEA, FROZEN).depth(3, 99).at(DUSK, NIGHT).level(9);
		fish("tuna", "Tuna", HUNTER, RARE, 16, 80, 250, 8, 300, 140, "Built like a torpedo and never stops moving.").in(DEEP_SEA).depth(6, 99).at(DAY).level(12);
		fish("gleamfin", "Gleamfin", GLOW, RARE, 14, 8, 30, 0.02, 0.8, 110, "A small lamp on a stalk. It is not lit for you.").in(DEEP_SEA).depth(8, 99).level(14);
		fish("spider_crab", "Spider Crab", SHELL, RARE, 14, 40, 90, 3, 20, 160, "Mostly leg. Slow enough to be caught.").in(DEEP_SEA).depth(10, 99).level(15);
		fish("anglerfish", "Anglerfish", GLOW, EPIC, 5, 30, 120, 2, 45, 460, "The lure is the least of it.").in(DEEP_SEA).depth(12, 99).at(NIGHT).level(20);
		fish("swordfish", "Swordfish", HUNTER, EPIC, 5, 150, 420, 30, 500, 520, "It fights the line like it fights everything.").in(DEEP_SEA).depth(8, 99).likes(Sky.STORM).level(22);
		fish("oarfish", "Oarfish", HUNTER, EPIC, 4, 250, 800, 30, 250, 900, "Long as a boat and silver all down. It only shows in a storm.").in(DEEP_SEA).needs(Sky.STORM).level(30);
	}

	private static void warm() {
		fish("parrotfish", "Parrotfish", SHOAL, UNCOMMON, 55, 25, 70, 0.5, 6, 30, "Blue and green, with a beak for biting coral.").in(WARM_SEA).at(DAY).level(4);
		fish("lionfish", "Lionfish", HUNTER, UNCOMMON, 35, 20, 45, 0.2, 1.3, 40, "Every fin is a warning.").in(WARM_SEA).at(DUSK, NIGHT).level(6);
		fish("grouper", "Grouper", BOTTOM, UNCOMMON, 40, 40, 150, 2, 70, 44, "It lives in one hole and defends it.").in(WARM_SEA).depth(4, 99).level(8);
		fish("manta", "Manta Ray", BOTTOM, RARE, 10, 200, 600, 100, 1_200, 380, "It glides under the boat as if checking it.").in(WARM_SEA).depth(6, 99).at(DAY).level(18);
	}

	private static void cold() {
		fish("arctic_char", "Arctic Char", SHOAL, UNCOMMON, 55, 25, 75, 0.3, 6, 28, "Red-bellied, from water that does not thaw.").in(FROZEN).level(3);
		fish("glass_icefish", "Glass Icefish", GLOW, UNCOMMON, 40, 10, 28, 0.03, 0.4, 36, "You can read through it.").in(FROZEN).at(NIGHT).level(9);
		fish("halibut", "Halibut", BOTTOM, RARE, 14, 80, 250, 5, 200, 210, "As wide as a door and half as thick.").in(FROZEN).depth(5, 99).level(16);
	}

	private static void cave() {
		fish("cave_loach", "Cave Loach", BOTTOM, COMMON, 90, 6, 15, 0.01, 0.05, 5, "Colourless, and quicker than it looks.").in(CAVE);
		fish("blind_cavefish", "Blind Cavefish", SHOAL, UNCOMMON, 50, 6, 14, 0.01, 0.06, 22, "No eyes, and it finds the hook anyway.").in(CAVE).depth(3, 99);
		fish("olm", "Olm", BOTTOM, RARE, 14, 20, 40, 0.02, 0.1, 130, "Pale as a candle and not much more solid.").in(CAVE).level(10);
		fish("squall_eel", "Squall Eel", HUNTER, RARE, 12, 60, 200, 0.5, 9, 170, "It comes up with the thunder and goes down with it.").in(RIVER, SEA, DEEP_SEA).needs(Sky.STORM).level(14);
	}

	private static void odd() {
		fish("twinned_perch", "Twinned Perch", ODD, UNCOMMON, 40, 14, 40, 0.1, 1.6, 60, "Two of the same fish, a hand apart. Only one is on the hook.").warp(10, 100).level(5);
		fish("static_trout", "Static Trout", ODD, UNCOMMON, 40, 22, 80, 0.2, 8, 70, "It hums. The bobber hums with it.").in(RIVER, FROZEN).warp(20, 100).level(8);
		fish("hollow_herring", "Hollow Herring", ODD, RARE, 18, 15, 38, 0.05, 0.7, 150, "Nothing inside. It still weighs the same.").in(SEA, DEEP_SEA).warp(35, 100).level(12);
		fish("reversed_carp", "Reversed Carp", ODD, RARE, 18, 30, 95, 0.8, 14, 220, "The scales run the wrong way. It swims against every current.").in(RIVER, SWAMP).warp(50, 100).level(18);
		fish("unfinished_bass", "Unfinished Bass", ODD, EPIC, 6, 30, 100, 0.5, 12, 520, "Drawn as far as the fins, then not.").copies(20).level(22);
		fish("overexposed_cod", "Overexposed Cod", ODD, EPIC, 6, 30, 90, 0.4, 12, 800, "White at the edges. Hard to look at.").at(DAY).warp(60, 100).level(30);
		fish("placeholder_pike", "Placeholder Pike", ODD, EPIC, 6, 50, 140, 1, 18, 900, "A grey block in the shape of a pike, with a label on it.").copies(40).level(28);
		fish("echo_eel", "Echo Eel", ODD, EPIC, 5, 40, 120, 0.3, 4, 1_500, "It arrives a second after it bites.").copies(60).at(NIGHT).level(32);
		fish("the_fish", "The Fish", ODD, LEGENDARY, 1, 40, 200, 1, 60, 25_000, "Plainly a fish. The copy had nothing else to go on.").copies(100).level(45);
		fish("mint_koi", "Mint Koi", ODD, UNCOMMON, 70, 25, 90, 0.4, 9, 90, "Pale green and in no hurry. Nothing about it means harm.").only(Depth.HEAVEN);
	}

	private static Fish vanilla(String id, String name, String item, Group group, Rarity rarity, int weight, int minCm, int maxCm, double minKg, double maxKg, int value) {
		return add(new Fish(id, name, group, rarity, weight, minCm, maxCm, minKg, maxKg, value, item, ""));
	}

	private static Fish fish(String id, String name, Group group, Rarity rarity, int weight, int minCm, int maxCm, double minKg, double maxKg, int value, String lore) {
		return add(new Fish(id, name, group, rarity, weight, minCm, maxCm, minKg, maxKg, value, null, lore));
	}

	private static Fish add(Fish fish) {
		ALL.add(fish);
		return fish;
	}

	public static List<Fish> all() {
		return List.copyOf(ALL);
	}

	/** The species with an item of their own. */
	public static List<Fish> custom() {
		return ALL.stream().filter(Fish::custom).toList();
	}

	public static @Nullable Fish byId(String id) {
		for (Fish fish : ALL) {
			if (fish.id.equals(id)) {
				return fish;
			}
		}
		return null;
	}

	/** The species a stack of this item id is, or null. Vanilla ids are matched too. */
	public static @Nullable Fish byItem(@Nullable String itemId) {
		if (itemId == null) {
			return null;
		}
		String bare = itemId.startsWith("minecraft:") ? itemId.substring("minecraft:".length()) : itemId;
		for (Fish fish : ALL) {
			if (bare.equals(fish.id)) {
				return fish;
			}
		}
		return null;
	}
}
