package com.civilcraft.faction;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** A few files the chip keeps together. Saved as is; the rules that change one are in {@link FactionRules}. */
public final class Faction {
	public String id = "";
	public String name = "";
	/** A dye colour name: the colour of the tag, of the members' names and of the settlement's banner. */
	public String color = "white";
	public UUID leader;
	public List<UUID> members = new ArrayList<>();
	/** When a member last left, in milliseconds. A faction waits as long as a player does before it takes someone new. */
	public long lostMember;
	/** The highest perk mark the average file level has reached. It never goes down. */
	public int marks;
	/** The perks picked so far, by name. A perk can be picked again at a later mark. */
	public List<String> picks = new ArrayList<>();
	/** Whether the free Cornerstone has been handed out. */
	public boolean stoneGiven;

	public boolean has(UUID player) {
		return members.contains(player);
	}

	public int count(FactionPerk perk) {
		return (int) picks.stream().filter(perk.name()::equals).count();
	}
}
