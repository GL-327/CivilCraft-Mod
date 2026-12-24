package com.civilcraft.faction;

import java.util.Locale;

/** What a faction can pick each time its average file level passes a mark. Every pick weighs about the same. */
public enum FactionPerk {
	HEALTH("Extra health", "+20 Health for every member"),
	STAMINA("Extra stamina", "+5 Health Regen for every member, so they are back on their feet sooner"),
	SLOT("Another member slot", "Room for one more member"),
	DEFENSE("Hardened plating", "+8 Defense for every member"),
	MINIONS("More minions", "Every member may place one more minion"),
	WISDOM("Sharper study", "+5 Skill Wisdom for every member");

	public static final int HEALTH_EACH = 20;
	public static final int REGEN_EACH = 5;
	public static final int DEFENSE_EACH = 8;
	public static final int WISDOM_EACH = 5;

	public final String label;
	public final String text;

	FactionPerk(String label, String text) {
		this.label = label;
		this.text = text;
	}

	public static FactionPerk named(String name) {
		for (FactionPerk perk : values()) {
			if (perk.name().equals(name.toUpperCase(Locale.ROOT))) {
				return perk;
			}
		}
		return null;
	}
}
