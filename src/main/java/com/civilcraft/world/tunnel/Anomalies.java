package com.civilcraft.world.tunnel;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.Loot;
import com.civilcraft.world.boss.EventSites;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyLog;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Finds;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.phys.Vec3;

/**
 * What a copy does on its own while people are in it. Its thin point opens for somebody who has not found it yet and comes
 * near (see {@link ThinSpot}). Copy 103.5 means no harm, so it lets small gifts fall instead (see {@link Gift}). Both end the
 * moment their copy closes, everyone leaves it or the server stops.
 */
final class Anomalies {
	static final int PERIOD = 20;
	/** How near somebody who has not found the thin point comes before it shows. */
	static final int RAISE = 40;
	/** And how far they go before it settles again, if it has not opened. */
	static final int SETTLE = 72;
	/** Rest after a thin point settles or is held, before it shows again. */
	static final int REST = 20 * 30;
	static final int GIFT_FIRST_MIN = 20 * 60;
	static final int GIFT_FIRST_MAX = 20 * 120;
	static final int GIFT_MIN = 20 * 60 * 3;
	static final int GIFT_MAX = 20 * 60 * 6;

	private static final Map<Copy, ThinSpot> ACTIVE = new HashMap<>();
	private static final Map<Copy, Long> RESTING = new HashMap<>();
	private static final Map<UUID, Long> NEXT_GIFT = new HashMap<>();
	private static final List<Gift> GIFTS = new ArrayList<>();

	private Anomalies() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			Tasks.every(PERIOD, Anomalies::tick);
			Tasks.every(5, Anomalies::quick);
		});
		ServerLifecycleEvents.SERVER_STOPPING.register(server -> clear());
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> clear());
		ServerPlayerEvents.LEAVE.register(player -> NEXT_GIFT.remove(player.getUUID()));
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("cca")
			.then(Commands.literal("thinspot").requires(Perms.admin()).executes(c -> {
				ServerPlayer player = c.getSource().getPlayerOrException();
				return forceSpot(player) ? 1 : 0;
			}))
			.then(Commands.literal("gift").requires(Perms.admin()).executes(c -> {
				ServerPlayer player = c.getSource().getPlayerOrException();
				if (Tunnel.copyNumber(player.level()) != Depth.HEAVEN) {
					Txt.send(player, "&cGifts only fall in copy 103.5.");
					return 0;
				}
				gift(player);
				return 1;
			}))));
	}

	/** Every spot and gift goes, with everything they made. */
	private static void clear() {
		ACTIVE.values().forEach(ThinSpot::stop);
		ACTIVE.clear();
		RESTING.clear();
		GIFTS.forEach(Gift::stop);
		GIFTS.clear();
		NEXT_GIFT.clear();
	}

	private static void quick() {
		for (ThinSpot spot : ACTIVE.values()) {
			spot.quickTick();
		}
	}

	private static void tick() {
		long now = Tasks.tick();
		List<Copy> loaded = CopyWorlds.loaded();
		for (Iterator<Map.Entry<Copy, ThinSpot>> it = ACTIVE.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<Copy, ThinSpot> entry = it.next();
			ThinSpot spot = entry.getValue();
			if (!spot.done() && (!loaded.contains(entry.getKey()) || spot.level().players().isEmpty()
				|| spot.phase() == ThinSpot.Phase.MARKED && seekers(entry.getKey(), spot.level(), spot.centre(), SETTLE).isEmpty())) {
				// The copy closed, everyone left it or nobody who needs it is near: it settles again.
				spot.stop();
			}
			if (!spot.done()) {
				spot.tick();
			}
			if (spot.done()) {
				it.remove();
				RESTING.put(entry.getKey(), now + REST);
			}
		}
		RESTING.keySet().removeIf(copy -> !loaded.contains(copy));
		boolean heaven = false;
		for (Copy copy : loaded) {
			ServerLevel level = CopyWorlds.level(copy);
			if (level.players().isEmpty()) {
				continue;
			}
			if (Tunnel.copyNumber(level) == Depth.HEAVEN) {
				heaven = true;
				gifts(level.players(), now);
				continue;
			}
			if (copy.uncounted() || ACTIVE.containsKey(copy) || now < RESTING.getOrDefault(copy, 0L)) {
				continue;
			}
			BlockPos point = CopyWorlds.sites(copy).thinPoint();
			if (level.hasChunkAt(point) && !seekers(copy, level, Vec3.atBottomCenterOf(point), RAISE).isEmpty()) {
				raise(copy, level, point);
			}
		}
		if (!heaven) {
			GIFTS.forEach(Gift::stop);
		}
		GIFTS.removeIf(Gift::done);
	}

	/** People in a copy within reach of a spot who have not found its thin point. */
	private static List<ServerPlayer> seekers(Copy copy, ServerLevel level, Vec3 at, double reach) {
		return level.players().stream().filter(player -> !player.isSpectator() && !CopyLog.foundThinPoint(player, copy)
			&& Math.hypot(player.getX() - at.x, player.getZ() - at.z) <= reach).toList();
	}

	/** Shows the thin point on its ground. Where nothing could come up through it, it goes straight on the file of whoever is there. */
	private static void raise(Copy copy, ServerLevel level, BlockPos point) {
		Vec3 ground = EventSites.ground(level, point.getX(), point.getZ());
		Vec3 centre = ground == null ? Vec3.atBottomCenterOf(point) : new Vec3(Math.floor(ground.x) + 0.5, ground.y, Math.floor(ground.z) + 0.5);
		if (level.getDifficulty() == Difficulty.PEACEFUL || !level.getGameRules().get(GameRules.SPAWN_MOBS)) {
			Finds.heldThinPoint(copy, seekers(copy, level, centre, RAISE));
			return;
		}
		ThinSpot spot = new ThinSpot(level, copy.reading(), copy.label, centre).onHeld(held -> Finds.heldThinPoint(copy, held));
		spot.mark();
		ACTIVE.put(copy, spot);
		CivilCraft.LOGGER.debug("The thin point of {} showed at {}", copy.label, BlockPos.containing(centre).toShortString());
	}

	private static boolean forceSpot(ServerPlayer player) {
		Copy copy = Copies.of(player.level());
		if (copy == null || copy.uncounted()) {
			Txt.send(player, "&cThin points are only in the copies on a line.");
			return false;
		}
		ThinSpot old = ACTIVE.remove(copy);
		if (old != null) {
			old.stop();
		}
		BlockPos point = CopyWorlds.sites(copy).thinPoint();
		if (!player.level().hasChunkAt(point)) {
			Txt.send(player, "&7The thin point of " + copy.label + " is at " + point.toShortString() + ". Its ground is not loaded.");
			return false;
		}
		raise(copy, player.level(), point);
		Txt.send(player, "&7The thin point of " + copy.label + " is at " + point.toShortString() + ".");
		return true;
	}

	// copy 103.5

	private static void gifts(List<ServerPlayer> players, long now) {
		ThreadLocalRandom random = ThreadLocalRandom.current();
		for (ServerPlayer player : players) {
			Long next = NEXT_GIFT.get(player.getUUID());
			if (next == null) {
				NEXT_GIFT.put(player.getUUID(), now + random.nextInt(GIFT_FIRST_MIN, GIFT_FIRST_MAX));
			} else if (now >= next) {
				NEXT_GIFT.put(player.getUUID(), now + random.nextInt(GIFT_MIN, GIFT_MAX));
				if (player.isAlive()) {
					gift(player);
				}
			}
		}
	}

	private static void gift(ServerPlayer player) {
		ServerLevel level = player.level();
		ThreadLocalRandom random = ThreadLocalRandom.current();
		double angle = random.nextDouble(Math.PI * 2), distance = random.nextDouble(2.5, 6);
		Vec3 ground = EventSites.ground(level, (int) Math.floor(player.getX() + Math.cos(angle) * distance),
			(int) Math.floor(player.getZ() + Math.sin(angle) * distance));
		if (ground == null || Math.abs(ground.y - player.getY()) > 6) {
			ground = player.position();
		}
		AnomalyLoot.Find find = AnomalyLoot.gift(random);
		ItemStack stack = Loot.resolve(find.item(), find.count());
		if (stack == null || stack.isEmpty()) {
			CivilCraft.LOGGER.warn("Copy 103.5 gift {} does not exist", find.item());
			return;
		}
		Gift gift = new Gift(level, player, ground, stack);
		gift.start();
		GIFTS.add(gift);
		ActionBar.flash(player, Txt.of("&dSomething is drifting down to you."), 60);
	}
}
