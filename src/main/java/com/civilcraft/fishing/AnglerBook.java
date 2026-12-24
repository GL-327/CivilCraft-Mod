package com.civilcraft.fishing;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

/** What one player has caught, kept with their profile: the best of each species and the log rewards already paid. */
public final class AnglerBook {
	/** One species as the player has caught it. */
	public static final class Entry {
		public int count;
		public int bestCm;
		public int bestGrams;
		public int trophies;
	}

	/** What a catch changed in the book. */
	public record Result(boolean first, boolean longest, boolean heaviest, boolean trophy) {
		public boolean record() {
			return longest || heaviest;
		}
	}

	public Map<String, Entry> species = new TreeMap<>();
	public Set<String> claimed = new HashSet<>();
	public long casts;
	/** Catches made in the right water since each tine of the trident last came up. */
	public Map<String, Integer> tineCasts = new TreeMap<>();
	/** The day the figures below are for. They start again each new day. */
	public long marketDay = -1;
	public long paidToday;
	public long paidForOrders;
	public Map<String, Integer> soldToday = new TreeMap<>();
	public long orderDay = -1;
	public java.util.List<FishOrders.Order> orders = new java.util.ArrayList<>();

	/** Starts the day's figures over when the day has changed. */
	public void rollDay(long today) {
		if (marketDay != today) {
			marketDay = today;
			paidToday = 0;
			paidForOrders = 0;
			soldToday = new TreeMap<>();
		}
	}

	/** Notes a catch. The first of a species is not called a record: there was nothing to beat. */
	public Result record(Fish fish, Sizing.Size size) {
		Entry entry = species.computeIfAbsent(fish.id, id -> new Entry());
		boolean first = entry.count == 0;
		boolean longest = !first && size.cm() > entry.bestCm;
		boolean heaviest = !first && size.grams() > entry.bestGrams;
		entry.count++;
		entry.bestCm = Math.max(entry.bestCm, size.cm());
		entry.bestGrams = Math.max(entry.bestGrams, size.grams());
		if (size.trophy()) {
			entry.trophies++;
		}
		return new Result(first, longest, heaviest, size.trophy());
	}

	public int caught(String id) {
		Entry entry = species.get(id);
		return entry == null ? 0 : entry.count;
	}

	/** How many different species have been caught. */
	public int kinds() {
		int kinds = 0;
		for (Entry entry : species.values()) {
			if (entry.count > 0) {
				kinds++;
			}
		}
		return kinds;
	}

	public int totalCaught() {
		int total = 0;
		for (Entry entry : species.values()) {
			total += entry.count;
		}
		return total;
	}
}
