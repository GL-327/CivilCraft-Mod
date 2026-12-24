package com.civilcraft.licence;

import java.util.Map;
import java.util.Set;

/** The rules of the Mining Licence without any game types in them. */
public final class LicenceMath {
	/** Raw items per compacted item. */
	public static final int COMPACT_AT = 160;

	/** What can be compacted: the mined item and the compacted item it becomes. */
	public static final Map<String, String> COMPACTABLE = Map.of(
		"cobblestone", "enchanted_cobblestone", "coal", "enchanted_coal", "raw_iron", "enchanted_iron", "raw_gold", "enchanted_gold",
		"redstone", "enchanted_redstone", "diamond", "enchanted_diamond", "obsidian", "enchanted_obsidian");

	/** What smelts: the raw item and the ingot. */
	public static final Map<String, String> SMELTED = Map.of("raw_iron", "iron_ingot", "raw_copper", "copper_ingot", "raw_gold", "gold_ingot");

	/** Blocks that a player may choose never to pick up, by the item they drop. */
	public static final Set<String> LEAVE_BEHIND = Set.of("cobblestone", "cobbled_deepslate", "dirt", "gravel", "sand", "netherrack", "tuff", "andesite", "granite", "diorite");

	private LicenceMath() {
	}

	/** The grade a player can take up next, or null when they hold all of them. */
	public static LicenceGrade next(LicenceData data) {
		LicenceGrade[] all = LicenceGrade.values();
		return data.held >= all.length ? null : all[data.held];
	}

	/** Whether the next grade's mark has been passed. */
	public static boolean reached(LicenceData data, LicenceGrade grade) {
		return data.mined >= grade.mark;
	}

	/** Grades open in order: only the next one can be taken, and only past its mark. */
	public static boolean canTake(LicenceData data, LicenceGrade grade) {
		return next(data) == grade && reached(data, grade);
	}

	public static int veinLimit(LicenceData data) {
		return data.on(LicenceGrade.WIDE_VEINS) ? LicenceGrade.WIDE_VEIN_LIMIT : LicenceGrade.VEIN_LIMIT;
	}

	/**
	 * Adds a mined item to the counter of its compacted item and returns how many compacted items that makes; what is left
	 * stays in {@code data.pockets}.
	 */
	public static int compact(LicenceData data, String compacted, int count) {
		int total = data.pockets.merge(compacted, count, Integer::sum);
		int made = total / COMPACT_AT;
		data.pockets.put(compacted, total % COMPACT_AT);
		return made;
	}
}
