package com.civilcraft.fishing;

import com.civilcraft.fishing.Fish.Group;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.jspecify.annotations.Nullable;

/**
 * The parts a rod is made of and what they do. A rod holds one part in each slot it has. A part only counts once the angler's
 * Fishing level reaches its level, and the sums are capped so a full rig is a good rod and not a broken one.
 */
public final class Tackle {
	public enum Slot {
		HOOK("Hook"), LINE("Line"), FLOAT("Float"), SINKER("Sinker"), BAIT("Bait");

		public final String label;

		Slot(String label) {
			this.label = label;
		}
	}

	/** Most extra bite speed (a percent) the parts can give, and the other caps. */
	public static final double MAX_SPEED = 60;
	public static final double MAX_SIZE = 0.35;
	public static final double MAX_RARE = 1.6;
	public static final double MAX_CREATURE = 4;
	/** Bait left in a rod, at most. */
	public static final int BAIT_CAPACITY = 64;

	/** One part. Speed is a percent of extra bite speed. Size closes that share of the gap to the biggest fish of a species. */
	public static final class Part {
		public final String id;
		public final String name;
		public final Slot slot;
		public final int level;
		double speed;
		double daySpeed;
		double nightSpeed;
		double wetSpeed;
		double size;
		double rare = 1;
		double creature;
		int depth;
		final Map<Group, Double> groups = new EnumMap<>(Group.class);
		String effect = "";

		Part(String id, String name, Slot slot, int level) {
			this.id = id;
			this.name = name;
			this.slot = slot;
			this.level = level;
		}

		Part speed(double value) {
			speed = value;
			return this;
		}

		Part day(double value) {
			daySpeed = value;
			return this;
		}

		Part night(double value) {
			nightSpeed = value;
			return this;
		}

		Part wet(double value) {
			wetSpeed = value;
			return this;
		}

		Part size(double value) {
			size = value;
			return this;
		}

		Part rare(double value) {
			rare = value;
			return this;
		}

		Part creature(double value) {
			creature = value;
			return this;
		}

		Part depth(int value) {
			depth = value;
			return this;
		}

		Part pulls(Group group, double times) {
			groups.put(group, times);
			return this;
		}

		Part says(String text) {
			effect = text;
			return this;
		}

		/** The one line the tooltip carries about what the part does. */
		public String effect() {
			return effect;
		}
	}

	/** What a rig adds up to at one moment. */
	public record Effects(double speed, double size, double rare, double creature, int depth, Map<Group, Double> groups) {
		public static final Effects NONE = new Effects(0, 0, 1, 0, 0, Map.of());

		/** The tackle's say over one fish: 1 leaves it alone, more draws it in. */
		public double bias(Fish fish) {
			double bias = groups.getOrDefault(fish.group, 1.0);
			return fish.rarity.ordinal() >= com.civilcraft.items.Rarity.RARE.ordinal() ? bias * rare : bias;
		}
	}

	/** The parts on one rod, by slot, and the bait left. */
	public static final class Rig {
		public final Map<Slot, String> parts = new LinkedHashMap<>();
		public int bait;

		public @Nullable String get(Slot slot) {
			return parts.get(slot);
		}
	}

	private static final Map<String, Part> PARTS = new LinkedHashMap<>();

	static {
		part(new Part("barbed_hook", "Barbed Hook", Slot.HOOK, 5).size(0.12).says("Bigger fish. They do not get off."));
		part(new Part("long_shank_hook", "Long-Shank Hook", Slot.HOOK, 10).pulls(Group.HUNTER, 1.5).says("Hunters take it more often."));
		part(new Part("treble_hook", "Treble Hook", Slot.HOOK, 15).speed(15).pulls(Group.SHOAL, 1.4).says("Quicker bites, and shoal fish come more often."));
		part(new Part("gaff_hook", "Gaff Hook", Slot.HOOK, 20).creature(2).rare(1.15).says("Things in the deep take it. Rare fish a little more."));
		part(new Part("fine_line", "Fine Line", Slot.LINE, 3).speed(10).size(-0.08).says("Hard to see, so quicker bites. It snaps on the biggest."));
		part(new Part("braided_line", "Braided Line", Slot.LINE, 12).size(0.12).rare(1.1).says("Bigger fish, and a few more rare ones."));
		part(new Part("cord_line", "Cord Line", Slot.LINE, 25).size(0.1).creature(1.5).says("Holds the heavy things. More creatures."));
		part(new Part("bright_float", "Bright Float", Slot.FLOAT, 2).day(20).says("+20% bite speed from dawn to dusk."));
		part(new Part("glow_float", "Glow Float", Slot.FLOAT, 6).night(25).pulls(Group.GLOW, 1.5).says("+25% bite speed at night. Glow fish come to it."));
		part(new Part("quill_float", "Quill Float", Slot.FLOAT, 10).wet(30).says("+30% bite speed in rain."));
		part(new Part("humming_float", "Humming Float", Slot.FLOAT, 18).pulls(Group.ODD, 2).says("Odd catches come twice as often."));
		part(new Part("lead_sinker", "Lead Sinker", Slot.SINKER, 4).depth(3).pulls(Group.BOTTOM, 1.25).says("Fishes 3 blocks deeper. Bottom fish a little more."));
		part(new Part("flat_sinker", "Flat Sinker", Slot.SINKER, 8).pulls(Group.SHELL, 1.6).pulls(Group.BOTTOM, 1.2).says("Shellfish come much more often."));
		part(new Part("trench_weight", "Trench Weight", Slot.SINKER, 18).depth(8).pulls(Group.GLOW, 1.4).says("Fishes 8 blocks deeper."));
		part(new Part("worm_bait", "Worm Bait", Slot.BAIT, 1).pulls(Group.SHOAL, 1.6).pulls(Group.BOTTOM, 1.3).says("Shoal and bottom fish."));
		part(new Part("cut_bait", "Cut Bait", Slot.BAIT, 5).pulls(Group.HUNTER, 1.8).says("Hunters."));
		part(new Part("crab_paste", "Crab Paste", Slot.BAIT, 5).pulls(Group.SHELL, 2.2).pulls(Group.BOTTOM, 1.2).says("Shellfish."));
		part(new Part("glow_grub", "Glow Grub", Slot.BAIT, 10).pulls(Group.GLOW, 2.5).says("Glow fish."));
		part(new Part("static_lure", "Static Lure", Slot.BAIT, 15).pulls(Group.ODD, 3).says("Odd catches, where there is warp to bring them."));
		part(new Part("chum", "Chum", Slot.BAIT, 8).speed(30).rare(1.2).says("+30% bite speed and a few more rare fish."));
	}

	private Tackle() {
	}

	private static void part(Part part) {
		PARTS.put(part.id, part);
	}

	public static List<Part> all() {
		return new ArrayList<>(PARTS.values());
	}

	public static @Nullable Part byId(@Nullable String id) {
		return id == null ? null : PARTS.get(id);
	}

	/** The slots a rod of this tier has. A plain vanilla rod is tier 0. */
	public static Set<Slot> slots(int rodTier) {
		if (rodTier <= 0) {
			return Set.of(Slot.HOOK, Slot.BAIT);
		}
		if (rodTier == 1) {
			return Set.of(Slot.HOOK, Slot.LINE, Slot.FLOAT, Slot.BAIT);
		}
		return Set.of(Slot.values());
	}

	/** Why this part cannot go on this rod, or null when it can. */
	public static @Nullable String refusal(Part part, int rodTier, int fishingLevel) {
		if (!slots(rodTier).contains(part.slot)) {
			return "This rod has no " + part.slot.label.toLowerCase(java.util.Locale.ROOT) + " fitting.";
		}
		if (fishingLevel < part.level) {
			return part.name + " needs Fishing " + part.level + ".";
		}
		return null;
	}

	/** What the rig adds up to for this angler now. Parts the rod has no slot for, or the angler is too low for, do nothing. */
	public static Effects effects(Rig rig, int rodTier, int fishingLevel, Hour hour, Sky sky) {
		double speed = 0;
		double size = 0;
		double rare = 1;
		double creature = 0;
		int depth = 0;
		Map<Group, Double> groups = new EnumMap<>(Group.class);
		for (Map.Entry<Slot, String> held : rig.parts.entrySet()) {
			Part part = byId(held.getValue());
			if (part == null || part.slot != held.getKey() || refusal(part, rodTier, fishingLevel) != null) {
				continue;
			}
			if (part.slot == Slot.BAIT && rig.bait <= 0) {
				continue;
			}
			speed += part.speed;
			speed += hour == Hour.NIGHT ? part.nightSpeed : part.daySpeed;
			speed += sky.atLeast(Sky.RAIN) ? part.wetSpeed : 0;
			size += part.size;
			rare *= part.rare;
			creature += part.creature;
			depth += part.depth;
			part.groups.forEach((group, times) -> groups.merge(group, times, (a, b) -> a * b));
		}
		return new Effects(Math.clamp(speed, 0, MAX_SPEED), Math.clamp(size, -0.1, MAX_SIZE), Math.min(MAX_RARE, rare), Math.min(MAX_CREATURE, creature), depth, groups);
	}
}
