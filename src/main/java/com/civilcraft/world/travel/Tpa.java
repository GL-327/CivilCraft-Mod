package com.civilcraft.world.travel;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.combat.CombatTag;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.text.Txt;
import com.civilcraft.politics.Government;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.copies.Copies;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.exceptions.SimpleCommandExceptionType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * {@code /tpa name} asks to travel to another player, who answers with {@code /tpaccept} or {@code /tpadeny}. An accepted
 * request holds the asker still for a short warm-up, then the chip lifts them to where the other player stands. The trip
 * has a cooldown, is refused in a fight, inside a copy or in the cells, and is called off if the asker moves or is hurt.
 */
public final class Tpa {
	private static final int SWEEP_TICKS = 5;

	private record Request(UUID asker, UUID target, long sentAt) {
	}

	private static final class Warmup {
		final UUID asker;
		final UUID target;
		final Vec3 from;
		final long endsAt;
		float health;

		Warmup(UUID asker, UUID target, Vec3 from, float health, long endsAt) {
			this.asker = asker;
			this.target = target;
			this.from = from;
			this.health = health;
			this.endsAt = endsAt;
		}
	}

	private static final Map<UUID, Request> REQUESTS = new HashMap<>();
	private static final Map<UUID, Warmup> WARMUPS = new HashMap<>();
	private static final Map<UUID, Long> READY_AT = new HashMap<>();

	private Tpa() {
	}

	public static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> {
			dispatcher.register(Commands.literal("tpa")
				.then(Commands.argument("player", EntityArgument.player()).executes(ctx -> {
					ask(ctx.getSource().getPlayerOrException(), EntityArgument.getPlayer(ctx, "player"));
					return 1;
				})));
			dispatcher.register(Commands.literal("tpaccept")
				.executes(ctx -> {
					accept(ctx.getSource().getPlayerOrException(), null);
					return 1;
				})
				.then(Commands.argument("player", EntityArgument.player()).executes(ctx -> {
					accept(ctx.getSource().getPlayerOrException(), EntityArgument.getPlayer(ctx, "player"));
					return 1;
				})));
			for (String name : new String[] {"tpdeny", "tpadeny"}) {
				dispatcher.register(Commands.literal(name)
					.executes(ctx -> {
						deny(ctx.getSource().getPlayerOrException(), null);
						return 1;
					})
					.then(Commands.argument("player", EntityArgument.player()).executes(ctx -> {
						deny(ctx.getSource().getPlayerOrException(), EntityArgument.getPlayer(ctx, "player"));
						return 1;
					})));
			}
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(SWEEP_TICKS, Tpa::sweep));
		ServerPlayerEvents.LEAVE.register(player -> forget(player.getUUID()));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			REQUESTS.clear();
			WARMUPS.clear();
			READY_AT.clear();
		});
	}

	private static void ask(ServerPlayer asker, ServerPlayer target) throws CommandSyntaxException {
		if (asker == target) {
			throw fail("You are already where you are.");
		}
		String own = blocker(asker);
		if (own != null) {
			throw fail("You are " + own + ", so the beacons will not take you.");
		}
		String theirs = blocker(target);
		if (theirs != null) {
			throw fail(target.getPlainTextName() + " is " + theirs + ", so the beacons will not take you there.");
		}
		int wait = TpaRules.secondsLeft(READY_AT.getOrDefault(asker.getUUID(), 0L), Tasks.tick());
		if (wait > 0) {
			throw fail("The beacons are still settling. Try again in " + Txt.time(wait) + ".");
		}
		if (WARMUPS.containsKey(asker.getUUID())) {
			throw fail("A beacon is already being raised for you.");
		}
		REQUESTS.put(asker.getUUID(), new Request(asker.getUUID(), target.getUUID(), Tasks.tick()));
		int timeout = Config.get().tpaTimeoutSeconds;
		Txt.send(asker, "&bThe chip asks the survey desk to raise a beacon on &f" + target.getPlainTextName() + "&b. They have " + Txt.time(timeout) + " to answer.");
		Txt.send(target, "&f" + asker.getPlainTextName() + " &basks to travel to you over the survey beacons. &f/tpaccept &bto allow it or &f/tpdeny &bto turn it down.");
	}

	private static void accept(ServerPlayer target, @Nullable ServerPlayer named) throws CommandSyntaxException {
		Request request = pick(target, named);
		ServerPlayer asker = Tasks.server().getPlayerList().getPlayer(request.asker());
		if (asker == null) {
			REQUESTS.remove(request.asker());
			throw fail("That player has gone.");
		}
		String theirs = blocker(target);
		if (theirs != null) {
			throw fail("You are " + theirs + ", so the beacons will not take anyone to you.");
		}
		String own = blocker(asker);
		if (own != null) {
			REQUESTS.remove(request.asker());
			throw fail(asker.getPlainTextName() + " is " + own + ", so the beacons will not take them.");
		}
		REQUESTS.remove(request.asker());
		long ends = Tasks.tick() + Config.get().tpaWarmupSeconds * 20L;
		WARMUPS.put(asker.getUUID(), new Warmup(asker.getUUID(), target.getUUID(), asker.position(), asker.getHealth(), ends));
		Txt.send(target, "&bYou let &f" + asker.getPlainTextName() + " &bin.");
		Txt.send(asker, "&f" + target.getPlainTextName() + " &banswered. The beacon is rising. Stand still for " + Txt.time(Config.get().tpaWarmupSeconds) + ".");
	}

	private static void deny(ServerPlayer target, @Nullable ServerPlayer named) throws CommandSyntaxException {
		Request request = pick(target, named);
		REQUESTS.remove(request.asker());
		Txt.send(target, "&7Request turned down.");
		ServerPlayer asker = Tasks.server().getPlayerList().getPlayer(request.asker());
		if (asker != null) {
			Txt.send(asker, "&c" + target.getPlainTextName() + " turned the request down.");
		}
	}

	/** The live request this player is answering: the one from {@code named}, or else the newest. */
	private static Request pick(ServerPlayer target, @Nullable ServerPlayer named) throws CommandSyntaxException {
		long now = Tasks.tick();
		int timeout = Config.get().tpaTimeoutSeconds;
		Request best = null;
		for (Request request : REQUESTS.values()) {
			if (!request.target().equals(target.getUUID()) || TpaRules.expired(request.sentAt(), now, timeout)) {
				continue;
			}
			if (named != null) {
				if (request.asker().equals(named.getUUID())) {
					return request;
				}
			} else if (best == null || request.sentAt() > best.sentAt()) {
				best = request;
			}
		}
		if (best == null) {
			throw fail(named == null ? "Nobody has asked to travel to you." : named.getPlainTextName() + " has not asked to travel to you.");
		}
		return best;
	}

	private static void sweep() {
		long now = Tasks.tick();
		int timeout = Config.get().tpaTimeoutSeconds;
		for (Iterator<Request> it = REQUESTS.values().iterator(); it.hasNext();) {
			Request request = it.next();
			if (TpaRules.expired(request.sentAt(), now, timeout)) {
				it.remove();
				ServerPlayer asker = Tasks.server().getPlayerList().getPlayer(request.asker());
				if (asker != null) {
					Txt.send(asker, "&7Your request to travel timed out.");
				}
			}
		}
		for (Warmup warmup : new ArrayList<>(WARMUPS.values())) {
			step(warmup, now);
		}
	}

	private static void step(Warmup warmup, long now) {
		ServerPlayer asker = Tasks.server().getPlayerList().getPlayer(warmup.asker);
		ServerPlayer target = Tasks.server().getPlayerList().getPlayer(warmup.target);
		if (asker == null || target == null) {
			WARMUPS.remove(warmup.asker);
			return;
		}
		Vec3 here = asker.position();
		String reason = null;
		if (TpaRules.moved(here.x - warmup.from.x, here.y - warmup.from.y, here.z - warmup.from.z)) {
			reason = "You moved.";
		} else if (TpaRules.hurt(warmup.health, asker.getHealth())) {
			reason = "You were hurt.";
		}
		warmup.health = Math.max(warmup.health, asker.getHealth());
		String own = blocker(asker);
		String theirs = blocker(target);
		if (reason == null && (own != null || theirs != null)) {
			reason = own != null ? "You are " + own + "." : target.getPlainTextName() + " is " + theirs + ".";
		}
		if (reason != null) {
			WARMUPS.remove(warmup.asker);
			Txt.send(asker, "&cThe beacon fades. " + reason);
			return;
		}
		if (now < warmup.endsAt) {
			return;
		}
		WARMUPS.remove(warmup.asker);
		READY_AT.put(asker.getUUID(), now + Config.get().tpaCooldownSeconds * 20L);
		Vec3 to = target.position();
		Sfx.burst(asker.level(), here.add(0, 1, 0), ParticleTypes.PORTAL, 18, 0.25);
		asker.teleportTo(target.level(), to.x, to.y, to.z, Set.of(), asker.getYRot(), asker.getXRot(), true);
		asker.resetFallDistance();
		Sfx.play(target.level(), to, SoundEvents.ENDERMAN_TELEPORT, 0.9f, 1.15f);
		Sfx.burst(target.level(), to.add(0, 1, 0), ParticleTypes.PORTAL, 18, 0.25);
		Txt.actionBar(asker, "&bThe beacon takes you to " + target.getPlainTextName());
	}

	private static @Nullable String blocker(ServerPlayer player) {
		return TpaRules.blocker(CombatTag.inCombat(player), Copies.of(player.level()) != null, Government.isJailed(player.getUUID()));
	}

	private static void forget(UUID id) {
		REQUESTS.remove(id);
		REQUESTS.values().removeIf(request -> request.target().equals(id));
		WARMUPS.remove(id);
		WARMUPS.values().removeIf(warmup -> warmup.target.equals(id));
	}

	private static CommandSyntaxException fail(String message) {
		return new SimpleCommandExceptionType(Component.literal(message)).create();
	}
}
