package com.civilcraft.world.copies.valhalla;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ability.mjolnir.Mjolnir;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.valhalla.Trials.Progress;
import com.civilcraft.world.copies.valhalla.Trials.Result;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Predicate;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The trials in the world: it reads what a player really does near the hall's spots and feeds {@link Trials}. Progress sits on the
 * player's profile. The last trial makes them worthy of Mjolnir.
 */
public final class TrialWorld {
	static final ProfileKey<Progress> KEY = ProfileKey.of("valhalla_trials", Progress.class, Progress::new);
	private static final Predicate<ServerLevel> COPY = level -> {
		Copy copy = Copies.of(level);
		return copy != null && copy.label.equals("G2");
	};
	/** Gametests name their own world as the hall. */
	static volatile @Nullable Predicate<ServerLevel> hallOverride;
	/** Whether a player has a shield up. A test swaps it, as a shield cannot be raised without a client. */
	static volatile Predicate<ServerPlayer> blocking = ServerPlayer::isBlocking;
	/** Whether a player is in water, swapped by a test for the same reason. */
	static volatile Predicate<ServerPlayer> swimming = ServerPlayer::isInWater;

	private static final class Live {
		double fall;
		boolean inPool;
		@Nullable Vec3 anchor;
		boolean acted;
	}

	private static final Map<UUID, Live> LIVE = new HashMap<>();
	private static boolean ready;

	private TrialWorld() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		Clues.init();
		TrialCommand.init();
		Tasks.every(1, TrialWorld::tick);
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> player instanceof ServerPlayer sp && level instanceof ServerLevel server && use(sp, server, hit.getBlockPos())
			? InteractionResult.SUCCESS_SERVER : InteractionResult.PASS);
		UseEntityCallback.EVENT.register((player, level, hand, entity, hit) -> player instanceof ServerPlayer sp && entity.entityTags().contains(Clues.WOLF_TAG)
			&& feed(sp, sp.getItemInHand(hand)) ? InteractionResult.SUCCESS_SERVER : InteractionResult.PASS);
		AttackEntityCallback.EVENT.register((player, level, hand, entity, hit) -> {
			if (player instanceof ServerPlayer sp) {
				acted(sp);
				if (entity.entityTags().contains(Clues.FIGHTER_TAG)) {
					apply(sp, trials().struckFighter(progress(sp), now(sp)));
					return InteractionResult.FAIL;
				}
				if (entity.entityTags().contains(Clues.RAVEN_TAG)) {
					return InteractionResult.FAIL;
				}
			}
			return InteractionResult.PASS;
		});
		UseItemCallback.EVENT.register((player, level, hand) -> {
			if (player instanceof ServerPlayer sp && !sp.getItemInHand(hand).is(Items.SHIELD)) {
				acted(sp);
			}
			return InteractionResult.PASS;
		});
		ServerLivingEntityEvents.AFTER_DEATH.register((entity, source) -> {
			if (entity.entityTags().contains(Clues.WOLF_TAG) && entity.level() instanceof ServerLevel level) {
				wolfDied(level);
			}
		});
		// A kill command or anything else that takes the wolf away without a death: it is just as dead. Putting it away when nobody is near is not.
		ServerEntityEvents.ENTITY_UNLOAD.register((entity, level) -> {
			if (entity.entityTags().contains(Clues.WOLF_TAG) && entity.getRemovalReason() == Entity.RemovalReason.KILLED) {
				wolfDied(level);
			}
		});
	}

	static boolean isHall(ServerLevel level) {
		Predicate<ServerLevel> over = hallOverride;
		return over != null ? over.test(level) : COPY.test(level);
	}

	static Trials trials() {
		Config c = Config.get();
		return new Trials(new Trials.Params(c.valhallaLeapFall, c.valhallaMercySeconds * 20, c.valhallaPatienceSeconds * 20, c.valhallaShieldSeconds * 20,
			(int) (c.valhallaShieldGapSeconds * 20), c.valhallaWellLevels, c.valhallaRetrySeconds * 20));
	}

	public static Progress progress(ServerPlayer player) {
		return Profiles.of(player).get(KEY);
	}

	static long now(ServerPlayer player) {
		return player.level().getServer().overworld().getGameTime();
	}

	private static Live live(ServerPlayer player) {
		return LIVE.computeIfAbsent(player.getUUID(), id -> new Live());
	}

	static void acted(ServerPlayer player) {
		if (hallPlayer(player)) {
			live(player).acted = true;
		}
	}

	private static boolean hallPlayer(ServerPlayer player) {
		return Config.get().valhallaTrials && isHall(player.level());
	}

	/** Whether a player is inside the hall's own walls and court, not in its forecourt or yard. */
	static boolean inside(com.civilcraft.world.copies.piece.SetPiece hall, ServerPlayer player) {
		return hall.shapes().getFirst().plan().covers(player.getBlockX(), player.getBlockZ());
	}

	private static double dist(ServerPlayer player, @Nullable BlockPos at) {
		return at == null ? Double.MAX_VALUE : Math.sqrt(player.distanceToSqr(at.getX() + 0.5, at.getY(), at.getZ() + 0.5));
	}

	private static double flat(ServerPlayer player, @Nullable BlockPos at) {
		return at == null ? Double.MAX_VALUE : Math.hypot(player.getX() - at.getX() - 0.5, player.getZ() - at.getZ() - 0.5);
	}

	private static void tick() {
		if (!Config.get().valhallaTrials) {
			return;
		}
		for (ServerLevel level : Tasks.server().getAllLevels()) {
			boolean hall = isHall(level);
			for (ServerPlayer player : level.players()) {
				if (hall) {
					BlockPos podium = Zones.at(Zones.PODIUM);
					if (podium != null && dist(player, podium) < 112) {
						Podiums.ensure(level);
					}
					step(player);
				} else if (progress(player).flag && progress(player).stage == Trials.HONESTY - 1) {
					apply(player, trials().leftHallWithPurse(progress(player), now(player)));
				}
			}
		}
	}

	/** One tick of one player in the hall. Public to the package so a test can drive it without waiting. */
	static void step(ServerPlayer player) {
		Progress p = progress(player);
		Trials t = trials();
		long now = now(player);
		Live live = live(player);
		boolean acted = live.acted;
		live.acted = false;
		switch (p.stage + 1) {
			case Trials.COURAGE -> {
				BlockPos pool = Zones.at(Zones.LEAP_POOL);
				boolean inPool = pool != null && swimming.test(player) && Math.abs(player.getX() - pool.getX() - 0.5) <= 4 && Math.abs(player.getZ() - pool.getZ() - 0.5) <= 4
					&& player.getY() > pool.getY() - 5 && player.getY() < pool.getY() + 3;
				boolean wet = swimming.test(player);
				if (!player.onGround() && !wet) {
					live.fall = player.fallDistance;
				}
				if (inPool && !live.inPool && live.fall >= 3) {
					apply(player, t.enteredPool(p, now, live.fall));
					live.fall = 0;
				} else if (player.onGround() && !wet) {
					// A long fall that ended on a floor counts as a try. A short one is only a hop down a step.
					if (live.fall >= t.params().leapFall()) {
						apply(player, t.fellElsewhere(p, now));
					}
					live.fall = 0;
				}
				live.inPool = inPool;
			}
			case Trials.MERCY -> {
				if (p.flag && dist(player, Zones.at(Zones.WOLF)) <= 24 && Clues.wolfAlive(player.level())) {
					apply(player, t.wolfAliveTick(p, now));
				}
			}
			case Trials.PATIENCE -> {
				BlockPos raven = Zones.at(Zones.RAVEN);
				boolean near = flat(player, raven) <= 6;
				Vec3 at = player.position();
				if (live.anchor == null || p.counter == 0) {
					live.anchor = at;
				}
				boolean still = !acted && at.distanceTo(live.anchor) <= 2;
				apply(player, t.stillTick(p, now, near, still));
			}
			case Trials.STRENGTH -> {
				boolean middle = flat(player, Zones.at(Zones.PAIR)) <= 3 && dist(player, Zones.at(Zones.PAIR)) <= 5;
				apply(player, t.shieldTick(p, now, middle, blocking.test(player)));
			}
			case Trials.HONESTY -> {
				var hall = Zones.hall();
				if (p.flag && hall != null && !inside(hall, player)) {
					apply(player, t.leftHallWithPurse(p, now));
				}
			}
			default -> {
			}
		}
	}

	/** A right click on a block of the hall: the purse, the bowl or the well. True when it was one of them. */
	static boolean use(ServerPlayer player, ServerLevel level, BlockPos hit) {
		if (!hallPlayer(player)) {
			return false;
		}
		Progress p = progress(player);
		Trials t = trials();
		long now = now(player);
		if (close(hit, Zones.at(Zones.TABLE))) {
			if (p.stage != Trials.HONESTY - 1) {
				return false;
			}
			if (!p.flag && now >= p.retryAt) {
				give(player, Clues.purse());
				t.purseTaken(p, now);
				Profiles.of(player).markDirty();
				Txt.send(player, "&7It is heavier than it looks. Nobody turns.");
			}
			return true;
		}
		if (close(hit, Zones.at(Zones.BOWL))) {
			if (p.stage != Trials.HONESTY - 1 || !p.flag) {
				return false;
			}
			if (takePurse(player)) {
				apply(player, t.purseBowled(p, now));
			}
			return true;
		}
		if (close(hit, Zones.at(Zones.WELL))) {
			if (p.stage != Trials.GIVING - 1) {
				return false;
			}
			Result result = t.paidLevels(p, now, player.experienceLevel);
			if (result.progressed()) {
				player.giveExperienceLevels(-t.params().wellLevels());
			}
			apply(player, result);
			return true;
		}
		return false;
	}

	private static boolean close(BlockPos a, @Nullable BlockPos b) {
		return b != null && a.distSqr(b) <= 2.5;
	}

	/** Cooked meat from the hand to the wolf. */
	static boolean feed(ServerPlayer player, ItemStack held) {
		if (!hallPlayer(player) || !isCookedMeat(held)) {
			return false;
		}
		Progress p = progress(player);
		if (p.stage != Trials.MERCY - 1 || p.flag) {
			return false;
		}
		trials().fedWolf(p, now(player));
		if (!p.flag) {
			return false;
		}
		held.shrink(1);
		Profiles.of(player).markDirty();
		Txt.send(player, "&7It eats. It does not take its eyes off you.");
		return true;
	}

	private static boolean isCookedMeat(ItemStack stack) {
		return stack.is(Items.COOKED_BEEF) || stack.is(Items.COOKED_PORKCHOP) || stack.is(Items.COOKED_MUTTON) || stack.is(Items.COOKED_CHICKEN)
			|| stack.is(Items.COOKED_RABBIT);
	}

	/** The wolf of the snare died. Everyone in the middle of the mercy trial fails it. */
	static void wolfDied(ServerLevel level) {
		Clues.noteWolfDied(level.getGameTime());
		BlockPos at = Zones.at(Zones.WOLF);
		for (ServerPlayer player : level.players()) {
			if (at != null && dist(player, at) <= 60) {
				apply(player, trials().wolfDied(progress(player), now(player)));
			}
		}
	}

	private static boolean takePurse(ServerPlayer player) {
		Inventory inv = player.getInventory();
		boolean took = false;
		for (int i = 0; i < inv.getContainerSize(); i++) {
			if (Clues.isPurse(inv.getItem(i))) {
				inv.setItem(i, ItemStack.EMPTY);
				took = true;
			}
		}
		return took;
	}

	private static void give(ServerPlayer player, ItemStack stack) {
		if (!player.getInventory().add(stack)) {
			player.drop(stack, false, net.minecraft.util.Prediction.SERVER_ONLY);
		}
	}

	/** Tells them what happened, pays the reward and makes them worthy at the end. */
	static void apply(ServerPlayer player, Result result) {
		if (result.kind() == Trials.Kind.NOTHING) {
			return;
		}
		Profiles.of(player).markDirty();
		if (result.failed()) {
			if (result.stage() == Trials.HONESTY) {
				takePurse(player);
			}
			Txt.send(player, "&7" + result.reason());
			return;
		}
		int stage = result.stage();
		Txt.send(player, "&6" + NOTES[stage - 1]);
		player.level().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, net.minecraft.sounds.SoundSource.PLAYERS, 1f, 0.6f);
		give(player, reward(stage));
		if (stage == Trials.COUNT) {
			Mjolnir.state().setWorthy(player.getStringUUID(), true);
			Mjolnir.changed();
		}
	}

	private static final String[] NOTES = {
		"The water takes you and gives you back. Something in the hall lets go of a breath.",
		"The wolf lies down. Somewhere a door that was never there is a little less shut.",
		"The raven bows its head. You were here long enough to be a guest.",
		"The two go on without you. They never saw you. That was the point.",
		"The bowl keeps the purse and the hall keeps count. It was never about the coin.",
		"The well is quiet. Far off, something heavy turns over and is glad."};

	static ItemStack reward(int stage) {
		return switch (stage) {
			case 1 -> new ItemStack(Items.GOLDEN_APPLE, 1);
			case 2 -> new ItemStack(Items.COOKED_BEEF, 16);
			case 3 -> new ItemStack(Items.EXPERIENCE_BOTTLE, 8);
			case 4 -> new ItemStack(Items.IRON_INGOT, 16);
			case 5 -> new ItemStack(Items.EMERALD, 12);
			default -> new ItemStack(Items.DIAMOND, 3);
		};
	}

	/** Puts a player at a stage for an admin. Going below the end takes the worthy mark away again. */
	public static void setStage(ServerPlayer player, int stage) {
		Progress p = progress(player);
		boolean was = p.done();
		Trials.set(p, stage);
		if (was && !p.done() && Mjolnir.state().setWorthy(player.getStringUUID(), false)) {
			Mjolnir.changed();
		}
		Profiles.of(player).markDirty();
	}
}
