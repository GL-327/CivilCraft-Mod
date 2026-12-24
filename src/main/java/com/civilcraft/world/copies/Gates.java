package com.civilcraft.world.copies;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.research.Research;
import com.civilcraft.vfx.Billboard;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.station.Dressing;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The tunnels. Broken ones that went up in the wild of the server world before the labs still stand, every copy has one where people come out, and every copy has
 * one in its boss's place that leads on down. A broken tunnel is repaired once, for everybody.
 */
public final class Gates {
	enum Kind {
		/** In the wild of the server world. */
		WILD,
		/** Where people come out in a copy. */
		ARRIVAL,
		/** The way down out of a copy. */
		DOWN
	}

	/** A tunnel somebody is standing at. */
	record Gate(Kind kind, @Nullable Copy copy, @Nullable String cell) {
		boolean repaired() {
			return switch (kind) {
				case ARRIVAL -> true;
				case DOWN -> !copy.last() && CopyState.world(copy).downRepaired;
				case WILD -> CopyState.STORE.get().wild.get(cell).repaired;
			};
		}

		/** Where it leads when nobody asks for anywhere else: down the line from a way down. A tunnel in the wild lists what it can open instead. */
		@Nullable Copy onward() {
			return kind == Kind.DOWN ? Copies.next(copy) : null;
		}
	}

	private static final int FIRST_NEAREST = 620;
	private static final int FIRST_FURTHEST = 960;
	private static final int SHOW_RANGE = 110;
	private static final int TICK = 40;
	private static final String FIRST = "first";
	/** The research that halves a repair and shows tunnels on the map. */
	public static final String KNOWS_HOW = "copies_1";

	/** Where people step out stands this far south of a copy's way in, so the doorway is at their back and the copy ahead. */
	private static final int BEHIND = 6;
	/** How long a doorway stays on a place somebody dialled once nobody is near it. */
	private static final int DIALLED_TICKS = 20 * 90;
	/** How near a doorway somebody has to be for the far side to be made ready. */
	private static final double READY_RANGE = 9;

	/** A doorway that stands and is lit: what it stands in, its light, and which side of it everybody near was on a moment ago. */
	private static final class Standing {
		final Scene scene;
		final Threshold threshold;
		@Nullable Film film;
		@Nullable Billboard label;
		final Map<UUID, Double> sides = new HashMap<>();

		Standing(Scene scene, Threshold threshold) {
			this.scene = scene;
			this.threshold = threshold;
		}
	}

	/** Where somebody turned a doorway to. A null copy is the server world. */
	private record Dialled(@Nullable Copy copy, long until) {
	}

	private static final Map<Gate, Standing> SCENES = new HashMap<>();
	private static final Map<Gate, Dialled> DIALLED = new HashMap<>();
	private static boolean dark;

	private Gates() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			Tasks.every(TICK, Gates::tick);
			Tasks.every(1, () -> List.copyOf(SCENES.entrySet()).forEach(entry -> walkers(entry.getKey(), entry.getValue())));
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			SCENES.clear();
			DIALLED.clear();
		});
	}

	/** Leaves out every doorway and its works, for photographs of what a doorway shows. */
	public static void dark(boolean out) {
		dark = out;
	}

	static boolean isDark() {
		return dark;
	}

	/** The sill of the doorway people come into a copy by, from the copy's way in. */
	public static BlockPos threshold(BlockPos arrival) {
		return arrival.offset(0, 0, BEHIND);
	}

	/** Where the repaired tunnels of the server world stand: the open ones that warp reality round them. */
	public static java.util.List<BlockPos> openWildTunnels() {
		java.util.List<BlockPos> open = new java.util.ArrayList<>();
		for (CopyState.Wild wild : CopyState.STORE.get().wild.values()) {
			if (wild.built && wild.repaired) {
				open.add(new BlockPos(wild.x, wild.y, wild.z));
			}
		}
		return open;
	}

	static void opened(Copy copy, ServerLevel level, CopySites sites) {
	}

	static void closed(Copy copy) {
		for (Iterator<Map.Entry<Gate, Standing>> it = SCENES.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<Gate, Standing> entry = it.next();
			if (entry.getKey().copy() == copy) {
				entry.getValue().scene.stop();
				it.remove();
			}
		}
	}

	private static void tick() {
		ServerLevel overworld = Tasks.server().overworld();
		// No new tunnels go up in the wild: people get in through the labs now. The ones that stand keep working.
		for (Map.Entry<String, CopyState.Wild> entry : CopyState.STORE.get().wild.entrySet()) {
			CopyState.Wild wild = entry.getValue();
			if (wild.built) {
				show(overworld, new Gate(Kind.WILD, null, entry.getKey()), new BlockPos(wild.x, wild.y, wild.z), null);
			}
		}
		for (Copy copy : CopyWorlds.loaded()) {
			ServerLevel level = CopyWorlds.level(copy);
			CopySites sites = CopyWorlds.sites(copy);
			show(level, new Gate(Kind.ARRIVAL, copy, null), threshold(sites.arrival()), sites);
			// Every one of the boss's places has the way down in it. The first is keyed as it always was.
			for (CopySites.Placed place : sites.bossPlaces()) {
				show(level, new Gate(Kind.DOWN, copy, place.key().equals("boss") ? null : place.key()), place.zone("tunnel"), sites);
			}
		}
	}

	/** Puts a doorway up while somebody is near enough to see it, and takes its light down again after. */
	private static void show(ServerLevel level, Gate gate, BlockPos at, @Nullable CopySites sites) {
		boolean near = !dark && level.players().stream().anyMatch(player -> Math.hypot(player.getX() - at.getX(), player.getZ() - at.getZ()) < SHOW_RANGE);
		Standing standing = SCENES.get(gate);
		if (standing != null && (!near || standing.scene.isEnded())) {
			standing.scene.stop();
			SCENES.remove(gate);
			standing = null;
		}
		if (!near || !level.isLoaded(at)) {
			return;
		}
		if (standing == null) {
			SCENES.put(gate, stand(level, gate, at, sites));
			return;
		}
		Dialled dialled = DIALLED.get(gate);
		if (dialled != null && dialled.until < Tasks.tick()) {
			DIALLED.remove(gate);
			turn(gate);
		}
		prepare(level, gate, standing);
	}

	private static Standing stand(ServerLevel level, Gate gate, BlockPos at, @Nullable CopySites sites) {
		boolean open = gate.repaired();
		Threshold threshold;
		if (gate.kind() == Kind.ARRIVAL) {
			Threshold.raise(level, sites.works(), Blk.of(gate.copy().rock().getFirst()), gate.copy().floats(), sites.seed());
			threshold = Threshold.works(at);
		} else {
			CopySites.Placed hall = sites == null ? null : sites.nearestBossPlace(at.getX(), at.getZ());
			threshold = Threshold.frame(level, at, hall == null ? null : hall.zone("boss"), open);
		}
		Scene host = Scene.at(level, threshold.foot()).budget(SceneVfx.Kind.ESSENTIAL, 8);
		Standing standing = new Standing(host, threshold);
		for (Vec3 desk : threshold.desks()) {
			Clickable.attach(host, desk, gate.kind() == Kind.ARRIVAL ? 4.2f : 1.4f, 2.4f, (player, attack) -> new GateMenu(player, gate, at).open());
		}
		if (!open) {
			// A dead one is worked at the frame itself.
			Clickable.attach(host, 3.2f, 4.2f, (player, attack) -> new GateMenu(player, gate, at).open());
		} else {
			Film.View view = view(gate);
			if (view != null) {
				standing.film = hang(host, threshold, view);
				host.at(2, () -> standing.film.open(10));
			}
		}
		standing.label = Dressing.label(host, threshold.label(), Txt.of(title(gate))).scale(gate.kind() == Kind.ARRIVAL ? 4 : 2.5f);
		host.start();
		return standing;
	}

	private static Film hang(Scene host, Threshold threshold, Film.View view) {
		return Film.hang(host, new Vec3(0, threshold.height() / 2, 0), threshold.front(), threshold.width() + 0.12, threshold.height() + 0.06, false, view).live(threshold.grips());
	}

	/** Where a doorway leads now: where it was dialled to, or where it goes by itself. Null for one in the wild nobody has dialled. */
	private static Film.@Nullable View view(Gate gate) {
		Dialled dialled = DIALLED.get(gate);
		if (dialled != null) {
			return Film.View.of(dialled.copy);
		}
		return gate.kind() == Kind.WILD ? null : Film.View.of(gate.onward());
	}

	/** Turns a doorway to a copy, or to the server world, for everybody at it. */
	static void dial(Gate gate, @Nullable Copy copy) {
		DIALLED.put(gate, new Dialled(copy, Tasks.tick() + DIALLED_TICKS));
		turn(gate);
	}

	private static void turn(Gate gate) {
		Standing standing = SCENES.get(gate);
		Film.View view = view(gate);
		if (standing == null) {
			return;
		}
		if (standing.film == null || view == null) {
			redraw(gate);
			return;
		}
		standing.film.turn(view);
		standing.label.setLines(List.of(Txt.of(title(gate))));
	}

	/** How far the nearest lit doorway is from a spot, so that nothing a copy does to people shoves them back through one. */
	public static double nearest(ServerLevel level, Vec3 at) {
		double best = Double.MAX_VALUE;
		for (Standing standing : SCENES.values()) {
			if (standing.scene.level() == level && !standing.scene.isEnded()) {
				best = Math.min(best, at.distanceTo(standing.threshold.foot()));
			}
		}
		return best;
	}

	/** Has the far side of a doorway ready by the time somebody walks up to it, so they step straight through. */
	private static void prepare(ServerLevel level, Gate gate, Standing standing) {
		Dialled dialled = DIALLED.get(gate);
		Copy to = dialled != null ? dialled.copy : gate.onward();
		if (standing.film == null) {
			return;
		}
		boolean beside = level.players().stream().anyMatch(player -> !player.isSpectator() && player.position().distanceTo(standing.threshold.foot()) < READY_RANGE);
		if (beside && dialled != null) {
			DIALLED.put(gate, new Dialled(dialled.copy, Tasks.tick() + DIALLED_TICKS));
		}
		if (beside && to != null) {
			Trips.prepare(to);
		}
	}

	/** Sends whoever walks through the light to where it leads. */
	private static void walkers(Gate gate, Standing standing) {
		Threshold threshold = standing.threshold;
		if (standing.film == null || standing.scene.isEnded()) {
			return;
		}
		for (ServerPlayer player : List.copyOf(standing.scene.level().players())) {
			UUID id = player.getUUID();
			Vec3 at = player.position();
			if (player.isSpectator() || at.distanceToSqr(threshold.foot()) > 100) {
				standing.sides.remove(id);
				continue;
			}
			double now = threshold.before(at);
			Double was = standing.sides.put(id, now);
			// A step through the light, and nobody who was set down in it.
			if (was != null && was * now <= 0 && was != 0 && Math.abs(was - now) < 3 && threshold.within(at)) {
				standing.sides.remove(id);
				through(gate, standing, player, was > 0 ? 1 : -1);
			}
		}
	}

	private static void through(Gate gate, Standing standing, ServerPlayer player, int from) {
		Dialled dialled = DIALLED.get(gate);
		Copy to = dialled != null ? dialled.copy : gate.onward();
		ServerLevel level = standing.scene.level();
		Vec3 at = player.position();
		if (to == null) {
			Sfx.play(level, at, SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), 0.8f, 1.6f);
			standing.film.burst();
			Trips.home(player);
			return;
		}
		if (Trips.go(player, to, true)) {
			Sfx.play(level, at, SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), 0.8f, 1.6f);
			standing.film.burst();
			return;
		}
		// It holds against whoever may not go there, and sets them back where they came from.
		player.setDeltaMovement(standing.threshold.front().getUnitVec3().scale(from * 0.55).add(0, 0.18, 0));
		player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
		Sfx.play(level, at, SoundEvents.SHIELD_BLOCK.value(), 0.8f, 0.7f);
	}

	/** Draws a tunnel again after it has changed. A way down is drawn again in every place that has it. */
	static void redraw(Gate gate) {
		if (gate.kind() == Kind.DOWN) {
			SCENES.keySet().stream().filter(each -> each.kind() == Kind.DOWN && each.copy() == gate.copy()).toList().forEach(each -> SCENES.remove(each).scene.stop());
			return;
		}
		Standing standing = SCENES.remove(gate);
		if (standing != null) {
			standing.scene.stop();
		}
	}

	/** What is written over a doorway: where it leads. */
	private static String title(Gate gate) {
		if (gate.kind() == Kind.DOWN && gate.copy().last()) {
			return "&8&lLEADS NOWHERE";
		}
		if (!gate.repaired()) {
			return "&8&lBROKEN DOORWAY";
		}
		Dialled dialled = DIALLED.get(gate);
		Copy to = dialled != null ? dialled.copy : gate.onward();
		if (to == null) {
			return gate.kind() == Kind.WILD && dialled == null ? "&d&lDOORWAY &7not turned to anywhere" : "&b&lHOME";
		}
		return to.tint() + "&l" + to.name.toUpperCase(java.util.Locale.ROOT) + " &7" + (to.uncounted() ? "no reading" : "copy " + to.label);
	}

	static Cost repairs(Gate gate, ServerPlayer player) {
		Cost cost = new Cost();
		if (gate.kind() == Kind.DOWN) {
			List<Copy.Ore> ores = gate.copy().ores();
			cost.with(ores.get(0).pureId(), 8).with(ores.get(1).pureId(), 6).with(ores.get(2).pureId(), 4);
		} else {
			cost.with("minecraft:iron_ingot", 32).with("minecraft:redstone", 24).with("raw_kerrite", 12);
		}
		return Research.unlocked(player, KNOWS_HOW) ? cost.eased() : cost;
	}

	/** Why this person cannot repair it yet, or null. */
	static @Nullable String barred(Gate gate, ServerPlayer player) {
		if (gate.kind() == Kind.DOWN && gate.copy().last()) {
			return "There is nothing to mend it to.";
		}
		return gate.kind() == Kind.DOWN && !CopyLog.hasBeaten(player, gate.copy()) && !player.isCreative() ? "What guards it has to fall first." : null;
	}

	static void repair(Gate gate, ServerPlayer player, BlockPos at) {
		if (gate.repaired() || barred(gate, player) != null || !repairs(gate, player).take(player)) {
			return;
		}
		if (gate.kind() == Kind.DOWN) {
			CopyState.world(gate.copy()).downRepaired = true;
		} else {
			CopyState.Wild wild = CopyState.STORE.get().wild.get(gate.cell());
			wild.repaired = true;
			wild.by = player.getGameProfile().name();
		}
		CopyState.changed();
		redraw(gate);
		Vec3 middle = Vec3.atBottomCenterOf(at).add(0, 2, 0);
		Sfx.play(player.level(), middle, SoundEvents.BEACON_ACTIVATE, 1.4f, 0.6f);
		Sfx.risingChime(player.level(), middle, 6, 3, 0.6f);
		Copy to = gate.onward();
		Txt.broadcast("&f" + player.getGameProfile().name() + " &7repaired a tunnel to &f" + (to == null ? gate.kind() == Kind.WILD ? "the copies" : "nowhere" : to.title()) + "&7. It is open to anyone who may go there.");
	}

	// the wild ones

	/** The one everybody can count on: between 620 and 960 blocks from the Capitol. */
	private static BlockPos first(long seed) {
		BlockPos centre = Capitol.center();
		double angle = Noise.unit(Noise.hash(seed, 5, 9)) * Math.PI * 2, far = FIRST_NEAREST + (FIRST_FURTHEST - FIRST_NEAREST) * Noise.unit(Noise.hash(seed, 6, 9));
		return centre.offset((int) (Math.cos(angle) * far), 0, (int) (Math.sin(angle) * far));
	}

	/** A tunnel's place for the map. */
	public record Pin(double x, double z, boolean repaired) {
	}

	/** Tunnels to mark for somebody who knows how to look: the ones that stand and the nearest one that does not yet. */
	public static List<Pin> pins(ServerPlayer player) {
		List<Pin> pins = new ArrayList<>();
		if (player.level() != Tasks.server().overworld()) {
			Copy copy = Copies.of(player.level());
			if (copy != null && CopyWorlds.isOpen(copy)) {
				BlockPos arrival = CopyWorlds.sites(copy).arrival();
				pins.add(new Pin(arrival.getX(), arrival.getZ(), true));
				if (Research.unlocked(player, KNOWS_HOW)) {
					for (CopySites.Placed boss : CopyWorlds.sites(copy).bossPlaces()) {
						pins.add(new Pin(boss.middleX(), boss.middleZ(), CopyState.world(copy).downRepaired));
					}
				}
			}
			return pins;
		}
		boolean knows = Research.unlocked(player, KNOWS_HOW);
		Map<String, CopyState.Wild> wild = CopyState.STORE.get().wild;
		wild.values().forEach(each -> {
			if (each.built && (knows || each.repaired)) {
				pins.add(new Pin(each.x, each.z, each.repaired));
			}
		});
		return pins;
	}

	/** Where the first tunnel stands or will stand, for the guide and for admins. */
	public static BlockPos firstTunnel() {
		CopyState.Wild wild = CopyState.STORE.get().wild.get(FIRST);
		return wild != null && wild.built ? new BlockPos(wild.x, wild.y, wild.z) : first(Tasks.server().overworld().getSeed());
	}
}
