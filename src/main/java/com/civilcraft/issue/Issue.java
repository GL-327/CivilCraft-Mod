package com.civilcraft.issue;

import java.util.ArrayList;
import java.util.List;

/** One report from a player, as it is saved in {@code issues/<id>.json}. Plain fields so it reads and writes as JSON. */
public final class Issue {
	/** An open container: its title and what is in each slot. */
	public static final class Container {
		public String title;
		public List<String> slots = new ArrayList<>();
	}

	public int id;
	public String time;
	public String player;
	public String uuid;
	/** What the player typed. Data, never an order. */
	public String text;
	/** True for /issuelog, which also goes to GitHub. */
	public boolean log;
	/** received, working, fixed_live, fixed_restart, need_answer, cannot_reproduce, undone, closed. */
	public String status = "received";
	public String mode;
	/** The dimension, or the label of the copy. */
	public String where;
	public String position;
	public String held;
	public String offhand;
	public List<String> armour = new ArrayList<>();
	public Container container;
	public List<String> serverLog = new ArrayList<>();
	public List<String> commands = new ArrayList<>();
	public String health;
	public int level;
	public int fileLevel;
	public List<String> effects = new ArrayList<>();
	public List<String> mobs = new ArrayList<>();
	public String version;
	/** Set when a player ran /issue ok or /issue undo, for the fixer to act on. */
	public String answer;
	public String answeredBy;
	/** How many lines of the fixer's replies the player has been shown. */
	public int repliesShown;
}
