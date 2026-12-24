package com.civilcraft.tutorial;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.gui.MenuCompass;
import com.civilcraft.core.guide.Guide;
import com.civilcraft.core.hud.Sidebar;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.level.PlayerLevels;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.Trips;
import com.civilcraft.world.copies.kinds.Leaflet;
import com.civilcraft.world.labs.Door;
import com.civilcraft.world.labs.Doors;
import com.civilcraft.world.labs.Parts;
import com.civilcraft.world.station.Station;
import com.civilcraft.world.station.StationType;
import com.civilcraft.world.station.StationTypes;
import com.civilcraft.world.station.Stations;
import com.civilcraft.world.travel.FastTravel;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.permission.v1.PermissionPredicates;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The walk through the Capitol that every new player gets. It runs the steps of {@link Steps} one at a time: a line says what to do, an
 * arrow, sparks and the line over the hotbar show where, and the step is over when the player has done it. Everything it puts in the
 * world is sent to that one player. Where the player stands in the steps is saved, so coming back resumes at the same step. They can
 * pass over a step, go back, stop and carry on from {@link TutorialMenu}, and {@link GuideMenu} has all of it to look up.
 */
public final class Tutorial {
	static final ProfileKey<TutorialData> DATA = ProfileKey.of("tutorial", TutorialData.class, TutorialData::new);

	/** How often the steps are looked at. Short, so that a tap of shift is not missed. */
	private static final int PERIOD = 2;
	/** How often the arrow, the scenes and the line over the hotbar are brought up to date. */
	private static final int SLOW = 10;
	private static final int JOIN_DELAY = 20;
	/** How long the walk waits for somebody who is on the way into the copy. A way that has not opened by then is not going to. */
	private static final int COPY_WAIT_TICKS = 600;
	/** A tap this soon belongs to the line before. Later but before the line has had its time, it counts once that is over. */
	static final int EARLY_TICKS = 16;
	/** This long on one step and the player is told once how to hear it again or pass over it. */
	static final int NUDGE_TICKS = 1200;
	/** How close to the board's mark a click counts as on the board. */
	private static final int BOARD_REACH = 2;
	private static final String NOT_ON_IT = "You are not on the walk. /tutorial starts it.";
	/** Past this many blocks beyond the Capitol's edge a player is told to walk back. */
	private static final double BEYOND = 24;

	/** What the tutorial keeps about a player while they are in it. It is rebuilt when they come back. */
	private static final class Session {
		final ServerPlayer owner;
		final Set<String> signals = new HashSet<>();
		final SneakTap sneak = new SneakTap();
		final Scenes scenes;
		@Nullable Step step;
		String line = "";
		long since;
		long waitedSince;
		long throughAt = -THROUGH_RETRY_TICKS;
		long besideRing;
		boolean tapped;
		/** The line was said while a menu covered the chat, so it is said again when the menu is closed. */
		boolean covered;
		boolean nudged;
		Anchor.Resolved target = new Anchor.Resolved(null, true);

		Session(ServerPlayer owner) {
			this.owner = owner;
			this.scenes = new Scenes(owner, () -> signal(owner, "boss"), () -> practiceMended(owner));
		}
	}

	private static final Map<UUID, Session> SESSIONS = new HashMap<>();

	static final Anchor.Places PLACES = new Anchor.Places() {
		@Override
		public Anchor.@Nullable Pos station(String type) {
			StationType found = StationTypes.get(type);
			if (found == null) {
				return null;
			}
			Station station = Stations.nearest(Tasks.server().overworld(), Capitol.center(), found, Capitol.radius());
			return station == null ? null : pos(station.anchor());
		}

		@Override
		public Anchor.@Nullable Pos marker(String name) {
			Capitol.Marker marker = Capitol.marker(name);
			return marker == null ? null : pos(Vec3.atBottomCenterOf(marker.pos()));
		}

		@Override
		public Anchor.@Nullable Pos copy(String name) {
			return discAt(name);
		}

		@Override
		public Anchor.Pos capitol() {
			return pos(Vec3.atBottomCenterOf(Capitol.center()));
		}
	};

	/** How long a player waits at the doorway before the tutorial walks them through a doorway that is not running. */
	static final long THROUGH_WAIT_TICKS = 200;
	/** How close to the ring's mark a player must come before the tutorial takes them through when the Capitol has no real doorway. */
	static final double THROUGH_REACH = 1.8;
	/** Standing this close to a running ring for {@link #BESIDE_TICKS} and still not through, the player is taken along. */
	static final double BESIDE_REACH = 4;
	static final long BESIDE_TICKS = 240;
	/** How far from the real ring the practice ring stands, along the hall's width. */
	static final double PRACTICE_GAP = 9;
	/** The tutorial does not ask for the way through more often than this while one trip is under way. */
	static final long THROUGH_RETRY_TICKS = 100;

	private Tutorial() {
	}

	/** The middle of The Leaflet's numbered disc named {@code 1.5:k}, with no height of its own, or null for any other name. */
	static Anchor.@Nullable Pos discAt(String name) {
		String prefix = Steps.COPY + ":";
		if (!name.startsWith(prefix)) {
			return null;
		}
		try {
			int k = Integer.parseInt(name.substring(prefix.length()));
			if (k < 1 || k > Steps.DISCS) {
				return null;
			}
			int[] at = Leaflet.stepAt(k);
			return new Anchor.Pos(at[0], Double.NaN, at[1]);
		} catch (NumberFormatException e) {
			return null;
		}
	}

	/**
	 * Whether to take a player through to the copy now. With a real doorway in the Capitol they walk into it themselves and are only
	 * carried through when it has not started after a while. With none they are taken once they stand at the practice ring's mark.
	 */
	static boolean takeThrough(boolean realDoor, boolean realRuns, double distance, long onStep) {
		if (!realDoor) {
			return distance <= THROUGH_REACH;
		}
		return !realRuns && onStep >= THROUGH_WAIT_TICKS;
	}

	/** Shows a player the way to a mark of the Capitol, as the directory does. */
	public static void lead(ServerPlayer player, String name, String marker) {
		WhereTo.lead(player, new WhereTo.Place(marker, name, "minecraft:compass", "", Anchor.marker(marker)));
	}

	public static void init() {
		PracticeItem.init();
		TutorialCommand.init();
		WhereTo.init();
		ServerPlayerEvents.JOIN.register(player -> Tasks.later(JOIN_DELAY, () -> onJoin(player)));
		ServerPlayerEvents.LEAVE.register(player -> {
			drop(player.getUUID());
			WhereTo.stop(player.getUUID());
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, Tutorial::tick));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			SESSIONS.values().forEach(session -> session.scenes.clear());
			SESSIONS.clear();
		});
		Doors.onPartUsed(Tutorial::realPartUsed);
		MainMenu.onHubOpened(player -> signal(player, "hub"));
		MainMenu.onOpened(Tutorial::opened);
		MainMenu.addDecorator(Tutorial::decorate);
		Stations.onUsed((player, station) -> signal(player, "station:" + station.type));
		// The board is a wall. With the menu's compass still in hand from the steps before, a click on it means the board.
		MenuCompass.leaveTo((player, pos) -> Flow.current(data(player)).id().equals("bounty_use") && running(player) && onBoard(pos));
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> player instanceof ServerPlayer sp && hand == InteractionHand.MAIN_HAND
			&& onBoard(hit.getBlockPos()) && bounty(sp) ? InteractionResult.SUCCESS : InteractionResult.PASS);
		MainMenu.add(95, Icon.of(Items.LECTERN).name("&dTutorial &7(/tutorial)").lore("&7The walk round the Capitol and", "&7a guide to everything here"), TutorialMenu::open);
		MainMenu.add(96, Icon.of(Items.WRITABLE_BOOK).name("&dWhat is new &7(/news)").lore("&7Everything the newest version", "&7brought, one thing at a time"), GuideMenu::news);
		Sidebar.addLine(1, player -> {
			TutorialData data = data(player);
			boolean bedrock = Viewers.bedrock(player);
			return Flow.running(data) ? Txt.of((bedrock ? "&b> &f" : "&b\u25B6 &f") + Words.fill(Flow.current(data).hint(), bedrock)) : null;
		});
		// Not in any menu and not suggested anywhere. It is there for whoever already knows it.
		CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) ->
			dispatcher.register(Commands.literal("endciviltutorial")
				.requires(PermissionPredicates.custom(context -> true, false))
				.executes(context -> end(context.getSource().getPlayerOrException()))));
	}

	/** Whether the player is in the tutorial now. */
	public static boolean running(ServerPlayer player) {
		return Flow.running(data(player));
	}

	/** Opens the practice auction house when this player is at that step. True when it did, and the real one is not to open. */
	public static boolean auction(ServerPlayer player) {
		TutorialData data = data(player);
		if (Flow.running(data) && !data.bought && Flow.current(data).id().equals("auction_use")) {
			TutorialAuction.open(player);
			return true;
		}
		return false;
	}

	/** Opens the tutorial's bounty when this player is at that step. True when it did, and the real menu is not to open. */
	public static boolean bounty(ServerPlayer player) {
		TutorialData data = data(player);
		if (Flow.running(data) && Flow.current(data).id().equals("bounty_use")) {
			new BountyMenu(player).open();
			return true;
		}
		return false;
	}

	/** The practice yard's board is where the tutorial's bounty is taken. */
	private static boolean onBoard(BlockPos clicked) {
		Capitol.Marker board = Capitol.marker(Steps.BOARD);
		return board != null && board.pos().distSqr(clicked) <= BOARD_REACH * BOARD_REACH;
	}

	/** A menu was opened from the hub or by its command. {@code name} is the entry's name or the start of it. */
	public static void opened(ServerPlayer player, String name) {
		signal(player, Steps.ENTRY + name.toLowerCase(Locale.ROOT));
	}

	/** Lights up the entry the step asks for, since on a phone an icon has no name until it is tapped. */
	private static Icon decorate(ServerPlayer player, Icon icon) {
		TutorialData data = data(player);
		String wanted = Flow.running(data) ? Steps.entry(Flow.current(data)) : null;
		return wanted != null && icon.plainName().toLowerCase(Locale.ROOT).startsWith(wanted) ? icon.copy().lore("", "&b&lThis is the one").glint() : icon;
	}

	static void signal(ServerPlayer player, String what) {
		if (running(player)) {
			session(player).signals.add(what);
		}
	}

	static TutorialData data(ServerPlayer player) {
		return Profiles.of(player).get(DATA);
	}

	static Anchor.Pos pos(Vec3 v) {
		return new Anchor.Pos(v.x, v.y, v.z);
	}

	private static Session session(ServerPlayer player) {
		Session session = SESSIONS.get(player.getUUID());
		if (session == null || session.owner != player) {
			if (session != null) {
				session.scenes.clear();
			}
			session = new Session(player);
			SESSIONS.put(player.getUUID(), session);
		}
		return session;
	}

	private static void drop(UUID id) {
		Session session = SESSIONS.remove(id);
		if (session != null) {
			session.scenes.clear();
		}
	}

	private static void onJoin(ServerPlayer player) {
		if (player.hasDisconnected()) {
			return;
		}
		TutorialData data = data(player);
		settle(player, data);
		boolean progress = Guide.welcomed(player) || PlayerLevels.level(player) > 1;
		switch (Flow.onJoin(data, progress, Config.get().tutorialOnJoin)) {
			case BEGIN -> begin(player, Steps.first().id());
			case SKIP -> {
				Flow.skip(data);
				Profiles.of(player).markDirty();
			}
			case NOTHING -> {
			}
		}
		if (!Flow.running(data)) {
			PracticeItem.clear(player);
		}
		if (Flow.paused(data)) {
			Lines.say(player, Lines.fill(player, "Welcome back, {name}. Your walk is waiting where you left it. /tutorial carries on with it.", ""));
		}
	}

	/**
	 * Starts the walk at a step. The first welcome of the site says the same things shorter, so it counts as given. All of the steps
	 * start on this side of the doorway, so somebody who is in the copy is brought home first.
	 */
	static void begin(ServerPlayer player, String step) {
		if (inCopy(player)) {
			Trips.home(player, () -> begin(player, step));
			return;
		}
		Flow.beginAt(data(player), step, new Random());
		Guide.markWelcomed(player);
		restart(player);
	}

	/** Takes down what stands for this player. If they are on the walk, their step then begins afresh and is said again. */
	static void restart(ServerPlayer player) {
		PracticeItem.clear(player);
		Profiles.of(player).markDirty();
		drop(player.getUUID());
	}

	/** The one button to press when in doubt: says the step again, carries on from where the walk was stopped or starts it. */
	static void go(ServerPlayer player) {
		TutorialData data = data(player);
		if (Flow.running(data)) {
			restart(player);
		} else if (!carryOn(player)) {
			begin(player, Steps.first().id());
		}
	}

	/** On to the next step, whether or not this one is done. */
	static void next(ServerPlayer player) {
		TutorialData data = data(player);
		if (!Flow.running(data)) {
			Lines.say(player, NOT_ON_IT);
			return;
		}
		Step step = Flow.current(data);
		if (step.id().equals(Steps.THROUGH) && !inCopy(player)) {
			// Without the way through there is no copy to be shown round.
			data.step = Steps.LAST;
			restart(player);
			return;
		}
		complete(player, data, step);
	}

	/** Back to the step before, or this one again when there is none before it on this side of the doorway. */
	static void back(ServerPlayer player) {
		TutorialData data = data(player);
		if (!Flow.running(data)) {
			Lines.say(player, NOT_ON_IT);
			return;
		}
		Flow.back(data, inCopy(player));
		restart(player);
	}

	/** Stops for now. The step is kept. */
	static void pause(ServerPlayer player) {
		if (!Flow.pause(data(player))) {
			Lines.say(player, NOT_ON_IT);
			return;
		}
		leave(player);
		Lines.say(player, "All right. The walk waits where you are and /tutorial carries on with it. /guide has everything to look up.");
	}

	private static boolean carryOn(ServerPlayer player) {
		boolean stopped = Flow.carryOn(data(player));
		if (stopped) {
			restart(player);
		}
		return stopped;
	}

	/** The command that ends it. It says nothing when there is nothing to end. */
	private static int end(ServerPlayer player) {
		if (!Flow.end(data(player))) {
			return 0;
		}
		leave(player);
		Lines.say(player, Lines.fill(player, "All right, {name}. Carry on.", ""));
		return 1;
	}

	/** Takes everything down for somebody who is no longer in it and brings them home from the copy. */
	private static void leave(ServerPlayer player) {
		restart(player);
		if (inCopy(player)) {
			Trips.home(player);
		}
	}

	/** Brings a player who has strayed back: home from the copy, or else to the Capitol the way /spawn does. */
	static void bringBack(ServerPlayer player) {
		if (Copies.of(player.level()) != null) {
			Trips.home(player);
		} else {
			FastTravel.warpToCapitol(player);
		}
	}

	private static boolean inCopy(ServerPlayer player) {
		Copy copy = Copies.of(player.level());
		return copy != null && copy.label.equals(Steps.COPY);
	}

	private static String prizeName(TutorialData data) {
		PrizeRoll.Prize prize = PrizeRoll.byId(data.prize);
		return prize == null ? "item" : prize.name();
	}

	private static void tick() {
		for (UUID id : List.copyOf(SESSIONS.keySet())) {
			ServerPlayer player = Tasks.server().getPlayerList().getPlayer(id);
			if (player == null || !running(player)) {
				drop(id);
			}
		}
		for (ServerPlayer player : List.copyOf(Tasks.server().getPlayerList().getPlayers())) {
			TutorialData data = data(player);
			if (Flow.running(data) && player.isAlive()) {
				run(player, data);
			}
		}
	}

	private static void run(ServerPlayer player, TutorialData data) {
		Session session = session(player);
		long now = Tasks.tick();
		boolean copy = inCopy(player);
		Step step = Flow.current(data);
		if (Trips.onTheWay(player) && wait(session, now)) {
			// Between two worlds: walking in, or put back where they logged out. Where they are is only known once they land.
			return;
		}
		if (session.step == null || Flow.leftTheCopy(step, session.step == step, copy)) {
			Step resumed = Flow.resume(data, copy);
			if (!resumed.id().equals(data.step)) {
				data.step = resumed.id();
				Profiles.of(player).markDirty();
			}
			step = resumed;
		}
		session.waitedSince = 0;
		if (session.step != step) {
			enter(player, data, session, step, now);
		}
		boolean menu = player.containerMenu != player.inventoryMenu;
		if (session.covered && !menu) {
			// The menu hid the chat and a phone shows no chat at all behind one.
			session.covered = false;
			session.since = now;
			Lines.say(player, session.line);
		}
		if (session.sneak.update(player.isShiftKeyDown(), now) && now - session.since >= EARLY_TICKS) {
			session.tapped = true;
		}
		if (now % SLOW < PERIOD) {
			session.target = Anchor.resolve(step.anchor(), step.fallback(), PLACES);
			session.scenes.update(step, session.target.pos(), session.signals.contains("boss"), SLOW);
			remind(player, session, step, now);
		}
		double distance = distance(player, session.target);
		if (step.id().equals(Steps.THROUGH)) {
			through(player, session, copy, distance, now);
		} else if (step.id().equals("door_mend") && session.scenes.ringWhole()) {
			session.signals.add("mend");
		}
		if (step.met(distance, session.tapped, session.signals, now - session.since, session.target.found())) {
			complete(player, data, step);
		}
	}

	/** True while there is still time to wait. */
	private static boolean wait(Session session, long now) {
		if (session.waitedSince == 0) {
			session.waitedSince = now;
		}
		return now - session.waitedSince <= COPY_WAIT_TICKS;
	}

	private static void enter(ServerPlayer player, TutorialData data, Session session, Step step, long now) {
		session.step = step;
		session.since = now;
		session.tapped = false;
		session.nudged = false;
		session.besideRing = 0;
		session.signals.clear();
		session.target = Anchor.resolve(step.anchor(), step.fallback(), PLACES);
		session.covered = player.containerMenu != player.inventoryMenu;
		PracticeItem.clear(player);
		switch (step.id()) {
			case "auction_use" -> {
				if (data.bought) {
					// Bought and gone in the same moment, before the step was over.
					session.signals.add("bought");
				} else if (data.coins == 0) {
					TutorialPurse.give(data, Steps.PRACTICE_COINS);
					Profiles.of(player).markDirty();
				}
			}
			case "door_mend" -> {
				boolean all = PracticeItem.give(player, Parts.SEGMENT, PracticeParts.SEGMENTS);
				all &= PracticeItem.give(player, Parts.LEAF, PracticeParts.LEAVES);
				if (!all) {
					Lines.say(player, "Your pack is full. The practice ring takes an empty hand just as well.");
				}
			}
			case Steps.THROUGH -> {
				// Passing over the practice must not leave the hall with a ring nobody can walk through.
				Door real = Capitol.doorwayDoor();
				if (real != null) {
					Doors.mend(Tasks.server().overworld(), real);
				}
			}
			default -> {
			}
		}
		session.line = Lines.fill(player, Steps.says(step, data, doorRuns()), prizeName(data));
		Lines.say(player, session.line);
	}

	/** Whether the hall's real doorway stands open for whoever walks into it. */
	private static boolean doorRuns() {
		Door real = Capitol.doorwayDoor();
		return real != null && Doors.carries(Tasks.server().overworld(), real);
	}

	/** Twice a second: the line over the hotbar with what to do and where, and once in a long wait how to get on. */
	private static void remind(ServerPlayer player, Session session, Step step, long now) {
		Lines.hint(player, hint(player, session, step));
		if (!session.nudged && now - session.since >= NUDGE_TICKS) {
			session.nudged = true;
			Lines.say(player, Lines.fill(player, strayed(player, step)
				? "The walk is at the Capitol. /spawn takes you there and /tutorial stops it for now."
				: "Take your time. /tutorial has buttons to hear this again, pass over it or stop for now.", ""));
		}
	}

	private static boolean strayed(ServerPlayer player, Step step) {
		return step.place() == Step.Place.CAPITOL && (player.level().dimension() != Level.OVERWORLD
			|| pos(player.position()).flatDistance(PLACES.capitol()) > Capitol.radius() + BEYOND);
	}

	private static String hint(ServerPlayer player, Session session, Step step) {
		boolean overworld = player.level().dimension() == Level.OVERWORLD;
		if (step.place() == Step.Place.CAPITOL && !overworld) {
			return "Go back to the Capitol";
		}
		boolean strayed = strayed(player, step);
		String what = strayed ? "Walk back to the Capitol" : Words.fill(step.hint(), Viewers.bedrock(player));
		Anchor.Pos to = strayed ? PLACES.capitol() : session.scenes.place(step, session.target.pos());
		if (to == null) {
			return what;
		}
		double rise = Double.isNaN(to.y()) ? 0 : to.y() - player.getY();
		return what + "&7: &f" + Heading.say(to.x() - player.getX(), to.z() - player.getZ(), rise, player.getYRot());
	}

	/** The practice ring is whole: the real doorway is mended for everybody, once, and the step is over. */
	private static void practiceMended(ServerPlayer player) {
		Door real = Capitol.doorwayDoor();
		if (real != null) {
			Doors.mend(Tasks.server().overworld(), real);
		}
		signal(player, "mend");
	}

	/** Walks the player into the copy when the doorway will not, and notices that they have gone through. */
	private static void through(ServerPlayer player, Session session, boolean inCopy, double distance, long now) {
		if (inCopy) {
			session.signals.add("copy");
			return;
		}
		boolean real = Capitol.doorwayDoor() != null;
		boolean runs = doorRuns();
		session.besideRing = runs && distance <= BESIDE_REACH ? session.besideRing + PERIOD : 0;
		boolean missed = session.besideRing >= BESIDE_TICKS;
		Copy copy = Copies.byLabel(Steps.COPY);
		if (copy != null && now - session.throughAt >= THROUGH_RETRY_TICKS && (missed || takeThrough(real, runs, distance, now - session.since))) {
			session.throughAt = now;
			session.besideRing = 0;
			if (real) {
				Lines.say(player, missed ? "It is the middle of the ring that takes you. Here, come along." : "The doorway is slow today. Here, come along.");
			}
			Trips.enter(player, copy);
		}
	}

	/**
	 * Uses a part on the practice ring, or whatever the ring wants next for null. True when this player is at that step, so the part
	 * has a ring to go to.
	 */
	static boolean fitPractice(ServerPlayer player, @Nullable String part) {
		TutorialData data = data(player);
		Session session = SESSIONS.get(player.getUUID());
		if (!Flow.running(data) || session == null || !Flow.current(data).id().equals("door_mend")) {
			return false;
		}
		session.scenes.fit(part, Tasks.tick());
		return true;
	}

	/** A real ring segment or aperture leaf used at that step fits the practice ring as well, and stays in the pack. */
	private static boolean realPartUsed(ServerPlayer player, String partId) {
		return (partId.equals(Parts.SEGMENT) || partId.equals(Parts.LEAF)) && fitPractice(player, partId);
	}

	/** Takes back real parts that an earlier version of the practice lent and never got back. */
	private static void settle(ServerPlayer player, TutorialData data) {
		if (data.lentSegments <= 0 && data.lentLeaves <= 0) {
			return;
		}
		takeBack(player, Parts.SEGMENT, data.lentSegments);
		takeBack(player, Parts.LEAF, data.lentLeaves);
		data.lentSegments = 0;
		data.lentLeaves = 0;
		Profiles.of(player).markDirty();
	}

	private static void takeBack(ServerPlayer player, String id, int lent) {
		int left = PracticeParts.toTakeBack(lent, held(player, id));
		for (int slot = 0; slot < player.getInventory().getContainerSize() && left > 0; slot++) {
			ItemStack stack = player.getInventory().getItem(slot);
			if (id.equals(CustomItems.idOf(stack))) {
				int taken = Math.min(left, stack.getCount());
				stack.shrink(taken);
				left -= taken;
			}
		}
		player.getInventory().setChanged();
	}

	private static int held(ServerPlayer player, String id) {
		int count = 0;
		for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
			ItemStack stack = player.getInventory().getItem(slot);
			count += id.equals(CustomItems.idOf(stack)) ? stack.getCount() : 0;
		}
		return count;
	}

	/** Flat distance to the anchor, or NaN with none. Far above or below counts as far. */
	private static double distance(ServerPlayer player, Anchor.Resolved target) {
		if (target.pos() == null) {
			return Double.NaN;
		}
		Anchor.Pos me = pos(player.position());
		return me.near(target.pos(), Double.MAX_VALUE) ? me.flatDistance(target.pos()) : Double.MAX_VALUE;
	}

	private static void complete(ServerPlayer player, TutorialData data, Step step) {
		if (step.leave() == Step.Effect.HOME) {
			Trips.home(player);
		}
		Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.5f, 1.4f);
		Step next = Flow.advance(data, Copies.byLabel(Steps.COPY) != null);
		Profiles.of(player).markDirty();
		if (next == null) {
			drop(player.getUUID());
		}
	}
}
