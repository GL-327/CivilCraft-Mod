package com.civilcraft.licence;

/**
 * The grades of the Mining Licence, in the order they open. A grade opens when the blocks a player has mined pass its
 * mark and the grade before it is held, and costs a fee. Each one is a convenience with its own switch.
 */
public enum LicenceGrade {
	COMPACTING("Compacting", 0, 0, "Mined ores and stone pack themselves into Enchanted items at 160. Each block and ore has its own switch, all off to begin with."),
	PACK_DROPS("Straight to the Pack", 250, 500, "What you mine goes into your pack. Only what does not fit falls."),
	LEAVE_BEHIND("Leave Behind", 1_000, 1_000, "A list of blocks you never pick up. They break and leave nothing."),
	SMELTING("Smelting", 2_500, 2_500, "Raw iron, copper and gold come out as ingots."),
	ORE_PING("Ore Ping", 4_000, 4_000, "A faint chime and a line on the action bar when ore lies within 6 blocks."),
	TORCHES("Torches from the Pack", 6_000, 5_000, "In the dark, a torch from your pack goes down at your feet as you mine."),
	DEPTH_READOUT("Depth Readout", 8_000, 6_000, "Your depth and the light at your feet on the action bar while you hold a pickaxe underground."),
	PICK_ALERT("Pick Alert", 10_000, 8_000, "A warning when the pick in your hand is down to its last tenth."),
	HAZARD_NOTICE("Hazard Notice", 13_000, 10_000, "A warning when the block you break has lava or water behind it."),
	VEIN_MINING("Vein Mining", 17_000, 15_000, "Sneak while you break an ore and the connected ore of that kind breaks with it, up to 12 blocks."),
	HAUL_REPORT("Haul Report", 22_000, 20_000, "When you stop mining, a note of what the trip brought in."),
	WIDE_VEINS("Wide Veins", 30_000, 30_000, "Vein Mining reaches 32 blocks instead of 12.");

	public static final int VEIN_LIMIT = 12;
	public static final int WIDE_VEIN_LIMIT = 32;

	public final String displayName;
	/** Blocks mined over the player's whole time on site. */
	public final long mark;
	public final long fee;
	public final String text;

	LicenceGrade(String displayName, long mark, long fee, String text) {
		this.displayName = displayName;
		this.mark = mark;
		this.fee = fee;
		this.text = text;
	}

	/** 1 for the first grade. */
	public int number() {
		return ordinal() + 1;
	}

	public String id() {
		return name().toLowerCase();
	}
}
