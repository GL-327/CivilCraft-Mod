package com.civilcraft.core.guide;

import com.civilcraft.core.config.Config;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.hud.Sidebar;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Sys;
import com.civilcraft.core.text.Txt;
import com.civilcraft.research.Research;
import com.civilcraft.research.ResearchNode;
import com.civilcraft.tutorial.Tutorial;
import com.civilcraft.world.capitol.Capitol;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.level.ServerPlayer;

/**
 * Tells a new player where to start and names the next useful thing after that. It keeps what each player has opened,
 * puts the first steps and the news on the hub, fills two sidebar lines and gives the odd reminder of a feature they never tried.
 * It speaks as the system, from the first join on. While somebody is on the tutorial it keeps quiet, since two voices with two
 * different next things to do are worse than one.
 */
public final class Guide {
	public static final class Data {
		public boolean welcomed;
		/** Keys of the first steps tried. */
		public Set<String> steps = new LinkedHashSet<>();
		/** Lower case names of every hub entry opened, and the keys of commands used. */
		public Set<String> opened = new LinkedHashSet<>();
		public Set<String> reminded = new LinkedHashSet<>();
		/** Keys of news the player has looked at since it became news. */
		public Set<String> looked = new LinkedHashSet<>();
		/** The newest version of the changelog the player has been told about. */
		public String changelog;
	}

	static Data dataOf(ServerPlayer player) {
		return Profiles.of(player).get(KEY);
	}

	/** A first step: the part of the hub entry's name that finds it, the command, how to say it and how the sidebar says it. */
	record Step(String key, String command, String line, String brief) {
	}

	/** A feature worth a reminder: the part of its hub entry's name and the line about it. */
	public record Feature(String key, String line) {
	}

	static final List<Step> STEPS = List.of(
		new Step("work orders", "/orders", "Open your work orders with /orders.", "open /orders"),
		new Step("research tree", "/research", "Open the research tree with /research.", "open /research"),
		new Step("crafting", "/craft", "See what you can make with /craft.", "open /craft"));

	public static final List<Feature> FEATURES = List.of(
		new Feature("skills", "Skills unopened. Find them in /cc under You."),
		new Feature("collections", "Collections unopened. The hub lists them under Progress."),
		new Feature("bestiary", "Bestiary unopened. Kills are recorded either way."),
		new Feature("auction", "Auction house unopened. Listings are under Trade in /cc."),
		new Feature("bank", "Bank unopened. Savings and loans are under Trade in /cc."),
		new Feature("fast travel", "Fast travel unopened. Waystones and the Capitol are listed."),
		new Feature("pets", "Pets unopened. Perks are listed in the pet menu."),
		new Feature("bounties", "Bounties unopened. Contracts are posted in the hub."));

	private static final ProfileKey<Data> KEY = ProfileKey.of("guide", Data.class, Data::new);
	private static final Map<String, Predicate<ServerPlayer>> NEWS = new java.util.LinkedHashMap<>();
	private static final Map<UUID, Long> JOINED = new HashMap<>();
	private static final Map<UUID, Long> LAST_REMINDER = new HashMap<>();
	private static final long MINUTE = 1200;
	/** Off while a test drives the screen itself: a hub that opens by itself would swallow the test's next click. */
	private static volatile boolean opensByItself = true;

	private Guide() {
	}

	public static void init() {
		Hints.init();
		Cues.init();
		Changelog.init();
		addNews("research tree", player -> {
			ResearchNode node = Research.recommended(player);
			return node != null && Research.canResearch(player, node);
		});
		MainMenu.addDecorator(Guide::decorate);
		MainMenu.onOpened(Guide::opened);
		ServerPlayerEvents.JOIN.register(player -> {
			JOINED.put(player.getUUID(), Tasks.tick());
			Tasks.later(60, () -> {
				if (opensByItself && Config.get().firstJoinGuide && !player.hasDisconnected() && !Tutorial.running(player)) {
					welcomeIfNew(player);
				}
			});
		});
		ServerPlayerEvents.LEAVE.register(player -> {
			JOINED.remove(player.getUUID());
			LAST_REMINDER.remove(player.getUUID());
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			Tasks.every((int) MINUTE, Guide::remindAll);
			Tasks.every(100, Guide::forgetOldNews);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			JOINED.clear();
			LAST_REMINDER.clear();
		});
		// A hint gives way to the lines that say what is going on.
		Sidebar.addDetail(8, player -> {
			String hint = Tutorial.running(player) ? null : Hints.next(player);
			return hint == null ? null : Txt.of("&7Next: &f" + hint);
		});
		Sidebar.addLine(98, player -> {
			// Only there when there is news. The mark swaps colour with the second, which is how often the sidebar is redrawn.
			if (Tutorial.running(player) || !hasNews(player)) {
				return null;
			}
			return Txt.of((Tasks.tick() / 20 % 2 == 0 ? "&e" : "&6") + "\u25cf &fNew &7in &f/cc");
		});
	}

	/** Whether the welcome opens by itself after a first join. Tests turn it off and call {@link #welcomeIfNew} when they want it. */
	public static void opensByItself(boolean on) {
		opensByItself = on;
	}

	/** Welcomes a player who has not been welcomed. Returns whether it did. */
	public static boolean welcomeIfNew(ServerPlayer player) {
		if (Profiles.of(player).get(KEY).welcomed) {
			return false;
		}
		welcome(player);
		return true;
	}

	/** Marks the player welcomed, opens the hub and names the three first steps. */
	static void welcome(ServerPlayer player) {
		Profiles.of(player).get(KEY).welcomed = true;
		Profiles.of(player).markDirty();
		Sys.say(player, "File opened. Three things to do first.");
		for (int i = 0; i < STEPS.size(); i++) {
			Sys.say(player, "Step " + (i + 1) + " of " + STEPS.size() + ". " + STEPS.get(i).line);
		}
		MainMenu.open(player);
	}

	public static boolean welcomed(ServerPlayer player) {
		return Profiles.of(player).get(KEY).welcomed;
	}

	/** Something else has welcomed them, so the three first steps are never read out on top of it. They stay badged on the hub. */
	public static void markWelcomed(ServerPlayer player) {
		Profiles.of(player).get(KEY).welcomed = true;
		Profiles.of(player).markDirty();
	}

	/** A command was used, or a hub entry opened. {@code key} is the part of the entry's name that finds it, in lower case. */
	public static void used(ServerPlayer player, String key) {
		opened(player, key);
		Tutorial.opened(player, key);
	}

	private static void opened(ServerPlayer player, String name) {
		Data data = Profiles.of(player).get(KEY);
		String lower = name.toLowerCase(Locale.ROOT);
		boolean changed = data.opened.add(lower);
		for (Step step : STEPS) {
			if (lower.contains(step.key)) {
				changed |= data.steps.add(step.key);
			}
		}
		for (String key : NEWS.keySet()) {
			if (lower.contains(key)) {
				changed |= data.looked.add(key);
			}
		}
		if (changed) {
			Profiles.of(player).markDirty();
		}
	}

	public static boolean ticked(ServerPlayer player, String stepKey) {
		return Profiles.of(player).get(KEY).steps.contains(stepKey);
	}

	/** The first step not tried yet, said short enough for the sidebar. */
	static String nextStep(ServerPlayer player) {
		for (Step step : STEPS) {
			if (!ticked(player, step.key)) {
				return step.brief;
			}
		}
		return null;
	}

	/** Badges the three first steps until tried and anything with news until looked at. Icons are shared, so it works on a copy. */
	public static Icon decorate(ServerPlayer player, Icon icon) {
		if (Tutorial.running(player)) {
			// The tutorial lights up the one entry it is asking for.
			return icon;
		}
		String name = icon.plainName().toLowerCase(Locale.ROOT);
		for (int i = 0; i < STEPS.size(); i++) {
			if (name.contains(STEPS.get(i).key) && !ticked(player, STEPS.get(i).key)) {
				return icon.copy().lore("", "&a&lStart here &7" + (i + 1) + " of " + STEPS.size()).glint();
			}
		}
		Data data = Profiles.of(player).get(KEY);
		for (Map.Entry<String, Predicate<ServerPlayer>> news : NEWS.entrySet()) {
			if (name.contains(news.getKey()) && !data.looked.contains(news.getKey()) && news.getValue().test(player)) {
				return icon.copy().lore("", "&eNew").glint();
			}
		}
		return icon;
	}

	/** Says an entry whose name holds the key has news while the test is true, until the player opens it. */
	public static void addNews(String key, Predicate<ServerPlayer> hasNews) {
		NEWS.put(key, hasNews);
	}

	static boolean hasNews(ServerPlayer player) {
		Data data = Profiles.of(player).get(KEY);
		for (Map.Entry<String, Predicate<ServerPlayer>> news : NEWS.entrySet()) {
			if (!data.looked.contains(news.getKey()) && news.getValue().test(player)) {
				return true;
			}
		}
		return false;
	}

	/** News that has ended can become news again later. */
	private static void forgetOldNews() {
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Set<String> looked = Profiles.of(player).get(KEY).looked;
			if (looked.removeIf(key -> NEWS.containsKey(key) && !NEWS.get(key).test(player))) {
				Profiles.of(player).markDirty();
			}
		}
	}

	/**
	 * Names one feature the player has never opened and has not been told about yet. Returns its key, or
	 * null when there is nothing left to name.
	 */
	public static String remind(ServerPlayer player) {
		Data data = Profiles.of(player).get(KEY);
		for (Feature feature : FEATURES) {
			boolean tried = data.opened.stream().anyMatch(name -> name.contains(feature.key));
			if (tried || data.reminded.contains(feature.key)) {
				continue;
			}
			data.reminded.add(feature.key);
			Profiles.of(player).markDirty();
			Sys.say(player, feature.line);
			return feature.key;
		}
		return null;
	}

	/** Once a minute: someone who has been here a while, is back at the Capitol and had no reminder lately gets one. */
	private static void remindAll() {
		long now = Tasks.tick();
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Long joined = JOINED.get(player.getUUID());
			Long last = LAST_REMINDER.get(player.getUUID());
			if (joined != null && !Tutorial.running(player) && now - joined >= 5 * MINUTE && (last == null || now - last >= 10 * MINUTE)
				&& Capitol.contains(player.level(), player.blockPosition()) && remind(player) != null) {
				LAST_REMINDER.put(player.getUUID(), now);
			}
		}
	}
}
