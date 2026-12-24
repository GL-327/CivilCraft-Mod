package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Tester;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.world.copies.BossPlaces;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.piece.Chutes;
import com.civilcraft.world.copies.piece.CrossingLand;
import com.civilcraft.world.copies.piece.CrossingRoad;
import com.civilcraft.world.copies.piece.ElephantCastle;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.lang.reflect.Method;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.BundlePacket;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;

/**
 * What only the pass does, on a running server and without a client: thirty seven of them walk, somebody rides in a castle, walks about in it and
 * gets off, the snow takes somebody one ramp down and leaves him alive, the Bull is only hurt from where he is thin and when he is gone the
 * column goes on over the top. Runs only when {@code CC_CROSSING} is set.
 */
public class CrossingOnServerTest {
	private record Step(String what, BooleanSupplier act) {
	}

	private final Deque<Step> steps = new ArrayDeque<>();
	private final List<String> bugs = new ArrayList<>();
	private final Set<Long> forced = new HashSet<>();
	private final double[] kept = new double[8];
	private int ticks, made, pushes;
	private ServerLevel level;
	private ServerPlayer player;
	private EmbeddedChannel channel;
	private CrossingLand land;
	private BlockPos lair;
	private PaintedBull bull;
	private Chutes.Chute chute;

	private static void log(String line) {
		System.out.println("[crossing] " + line);
	}

	private void check(boolean good, String line) {
		if (!good) {
			bugs.add(line);
		}
		log((good ? "ok " : "BUG ") + line);
	}

	private void once(String what, Runnable act) {
		steps.add(new Step(what, () -> {
			act.run();
			return true;
		}));
	}

	private void until(String what, int most, BooleanSupplier act) {
		steps.add(new Step(what, () -> {
			if (act.getAsBoolean()) {
				return true;
			}
			if (ticks >= most) {
				check(false, what + " took more than " + most + " ticks");
				return true;
			}
			return false;
		}));
	}

	private static Object call(Object on, Class<?> of, String name, Object... with) {
		for (Method method : of.getDeclaredMethods()) {
			if (method.getName().equals(name) && method.getParameterCount() == with.length) {
				try {
					method.setAccessible(true);
					return method.invoke(on, with);
				} catch (ReflectiveOperationException e) {
					throw new IllegalStateException(name, e);
				}
			}
		}
		throw new IllegalStateException(name);
	}

	private void load(Vec3 at, int reach) {
		for (int cx = (int) Math.floor(at.x) - reach >> 4; cx <= (int) Math.floor(at.x) + reach >> 4; cx++) {
			for (int cz = (int) Math.floor(at.z) - reach >> 4; cz <= (int) Math.floor(at.z) + reach >> 4; cz++) {
				if (forced.add(ChunkPos.pack(cx, cz))) {
					level.getChunk(cx, cz);
					level.setChunkForced(cx, cz, true);
				}
			}
		}
	}

	private void to(Vec3 at) {
		load(at, 20);
		player.teleportTo(at.x, at.y, at.z);
	}

	private Vec3 world(Vec3 local) {
		return local.add(land.x, 0, land.z);
	}

	private Procession column() {
		return Procession.of(level);
	}

	/** Reads what a client would have been told, and goes where it says as a client would. */
	private void read() {
		for (Object out; (out = channel.readOutbound()) != null; ) {
			take(out);
		}
	}

	private void take(Object out) {
		if (out instanceof BundlePacket<?> bundle) {
			bundle.subPackets().forEach(this::take);
		} else if (out instanceof ClientboundAddEntityPacket) {
			made++;
		} else if (out instanceof ClientboundSetEntityMotionPacket told && told.id() == player.getId() && !player.isPassenger()) {
			pushes++;
			Vec3 to = player.position().add(told.movement());
			player.setPos(to.x, to.y, to.z);
		}
	}

	private int nearestTo(double s) {
		int best = 0;
		for (int i = 0; i < Procession.COUNT; i++) {
			if (Math.abs(column().now(i).s() - s) < Math.abs(column().now(best).s() - s)) {
				best = i;
			}
		}
		return best;
	}

	private ServerPlayer join(MinecraftServer server, Vec3 at) {
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "pass-visitor"), false);
		ServerPlayer visitor = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		channel = new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, visitor, cookie);
		visitor.teleportTo(level, at.x, at.y, at.z, Set.of(), 0, 0, true);
		visitor.setGameMode(GameType.SURVIVAL);
		Tester.set(visitor.getUUID(), true);
		return visitor;
	}

	private void column(Copy copy) {
		until("the column wakes", 120, () -> column() != null && SnowSlides.of(level) != null);
		once("looking at it", () -> {
			land = column().land;
			log("the pass is at " + land.x + " " + land.z);
			kept[0] = column().now(4).s();
			double worst = 0;
			for (int i = 1; i < Procession.COUNT; i++) {
				double apart = column().now(i - 1).s() - column().now(i).s();
				worst = Math.max(worst, Math.abs((apart < 0 ? apart + Procession.OUT - Procession.IN : apart) - Procession.APART));
			}
			check(worst < 0.001, "they are " + Procession.APART + " apart, at the worst " + worst + " more or less");
		});
		until("forty ticks", 60, () -> ticks >= 40);
		once("how far they came", () -> {
			double gone = column().now(4).s() - kept[0];
			check(Math.abs(gone - 40 * Procession.SPEED) < 1, "in two seconds one of them walks " + gone + " blocks");
			check(made > 40, made + " things were sent to somebody who looks on");
		});
	}

	private void ride() {
		once("getting on", () -> {
			int one = nearestTo(760);
			kept[1] = one;
			Procession.Place place = column().now(one);
			to(place.on(-1, ElephantCastle.WALK + 0.8, 0));
			log("number " + one + " is at " + (int) place.s());
		});
		until("stepping on to a castle", 40, () -> {
			if (column().howdah.rides(player)) {
				return true;
			}
			Vec3 at = column().now((int) kept[1]).on(-1, ElephantCastle.WALK + 0.8, 0);
			player.teleportTo(at.x, at.y, at.z);
			return false;
		});
		once("where he stands", () -> {
			check(column().howdah.castle(player) == (int) kept[1], "whoever comes down on a castle rides on it");
			kept[2] = column().howdah.on(player) == null ? 0 : column().howdah.on(player).x;
			player.setYRot((float) Math.toDegrees(column().now((int) kept[1]).heading()) - 90);
			player.setLastClientInput(new Input(true, false, false, false, false, false, false));
		});
		until("walking in it", 60, () -> {
			load(player.position(), 16);
			return ticks >= 30;
		});
		once("having walked", () -> {
			Vec3 on = column().howdah.on(player);
			check(on != null && on.x > kept[2] + 1.5, "he has walked forward in it from " + kept[2] + " to " + (on == null ? "nowhere" : on.x));
			check(on != null && Math.abs(on.y - ElephantCastle.WALK) < 9, "and is still up on the wall, at " + (on == null ? "" : on.y));
			player.setLastClientInput(new Input(false, false, false, false, false, false, false));
			kept[3] = column().now((int) kept[1]).s();
		});
		until("being carried", 120, () -> {
			load(player.position(), 16);
			return ticks >= 80;
		});
		once("having been carried", () -> {
			Procession.Place place = column().now((int) kept[1]);
			Vec3 on = column().howdah.on(player);
			double off = on == null ? 99 : player.position().distanceTo(place.on(on.x, on.y, on.z));
			check(place.s() - kept[3] > 80 * Procession.SPEED - 2 && off < 3, "it has carried him " + (place.s() - kept[3]) + " blocks and he is " + off + " from where he should be");
			call(column().howdah, Howdah.class, "open", player, (int) kept[1]);
			int full = 0;
			for (Slot slot : player.containerMenu.slots) {
				full += slot.container != player.getInventory() && slot.hasItem() ? 1 : 0;
			}
			check(player.containerMenu != player.inventoryMenu && full > 0, "there are " + full + " things in the store of the castle");
			player.closeContainer();
			player.stopRiding();
		});
		until("getting off", 40, () -> ticks > 3);
		once("having got off", () -> {
			check(!column().howdah.rides(player), "he is off it");
			check(player.hasEffect(MobEffects.SLOW_FALLING), "and comes down slowly");
			player.removeAllEffects();
		});
	}

	private void snow() {
		once("going to a gully", () -> {
			chute = Chutes.all().stream().filter(each -> each.ramp() == 2).min(java.util.Comparator.comparingDouble(each -> Math.abs(each.road().x))).orElse(Chutes.all().getFirst());
			for (double far = chute.enters() - 40; far < chute.length(); far += 20) {
				load(world(chute.at(far)), 24);
			}
			Damage.heal(player, 1e9);
			log("the snow of ramp " + chute.ramp() + " comes over the road at " + chute.road());
		});
		until("the snow takes him", 4000, () -> {
			SnowSlides snow = SnowSlides.of(level);
			if (pushes > 0) {
				return true;
			}
			Vec3 road = world(chute.road());
			player.teleportTo(road.x, road.y, road.z);
			if (snow != null && !snow.busy()) {
				snow.start(chute);
				kept[4] = Vitals.hp(player);
				pushes = 0;
			}
			return false;
		});
		until("it puts him down", 400, () -> SnowSlides.of(level) != null && !SnowSlides.of(level).busy() && ticks > 40);
		once("where he is now", () -> {
			double down = chute.road().y - player.getY();
			check(down > 25 && down < 110, "the snow took him " + (int) down + " blocks down, with " + pushes + " pushes");
			check(player.isAlive() && Vitals.hp(player) > 0.8 * Vitals.maxHp(player), "and he is alive, with " + Vitals.hp(player) + " of " + Vitals.maxHp(player));
			BlockPos under = BlockPos.containing(player.position());
			int air = 0;
			while (air < 20 && level.getBlockState(under.below(air + 1)).getCollisionShape(level, under.below(air + 1)).isEmpty()) {
				air++;
			}
			check(air < 6, "the ground is " + air + " blocks under him");
		});
	}

	private Vec3 on(double a, double b) {
		return ((Vec3) call(bull, PaintedBull.class, "on", a, 0.0, b)).add(0, 0.1, 0);
	}

	private void bull(Copy copy, CopySites sites) {
		once("going to the Bull", () -> {
			lair = sites.nearestBossPlace(sites.arrival().getX(), sites.arrival().getZ()).zone("boss");
			load(Vec3.atCenterOf(lair), 64);
			player.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, -1, 4));
			to(Vec3.atBottomCenterOf(lair).add(6, 0, 0));
		});
		until("he comes", 900, () -> {
			player.teleportTo(lair.getX() + 6.5, lair.getY(), lair.getZ() + 0.5);
			Damage.heal(player, 1e9);
			bull = (PaintedBull) call(null, BossPlaces.class, "fight", copy);
			return bull != null;
		});
		// He cannot be hurt while the chip reads out what he does.
		until("he gets up", 700, () -> ticks >= 460);
		once("hitting him", () -> {
			if (bull == null) {
				return;
			}
			Vec3 side = on(0, 9);
			player.teleportTo(side.x, side.y, side.z);
			float before = bull.boss().getHealth();
			Damage.deal(bull.boss(), player, Hit.trueDamage(Vitals.maxHp(bull.boss()) * 0.02).ignoringIFrames());
			check(bull.boss().getHealth() == before, "from the side there is nothing to hit");
			Vec3 front = on(17, 0);
			player.teleportTo(front.x, front.y, front.z);
			Damage.deal(bull.boss(), player, Hit.trueDamage(Vitals.maxHp(bull.boss()) * 0.02).ignoringIFrames());
			check(bull.boss().getHealth() < before, "from in front there is");
		});
		until("beating him", 4000, () -> {
			if (bull == null || call(null, BossPlaces.class, "fight", copy) != bull) {
				return true;
			}
			Damage.heal(player, 1e9);
			Vec3 front = on(17, 0);
			player.teleportTo(front.x, front.y, front.z);
			if (ticks % 4 == 0) {
				Damage.deal(bull.boss(), player, Hit.trueDamage(Vitals.maxHp(bull.boss()) * 0.02).ignoringIFrames());
			}
			return false;
		});
		once("he is gone", () -> check(column().open(), "with him gone the way over the top is open"));
		until("somebody goes round the last turn", 1500, () -> {
			Vec3 near = world(CrossingRoad.at(CrossingRoad.rampFrom(5), 0));
			player.teleportTo(near.x, near.y, near.z);
			load(near, 24);
			for (int i = 0; i < Procession.COUNT; i++) {
				if (column().now(i).s() > Procession.OUT + 40 && column().now(i).whole() > 0.99) {
					log("number " + i + " is past the last turn after " + ticks + " ticks, at " + column().now(i).at());
					return true;
				}
			}
			return false;
		});
	}

	@GameTest(maxTicks = 30000)
	public void theColumnWalks(GameTestHelper helper) {
		if (System.getenv("CC_CROSSING") == null) {
			helper.succeed();
			return;
		}
		MinecraftServer server = helper.getLevel().getServer();
		Copy copy = Copies.byLabel("E12");
		level = CopyWorlds.level(copy);
		CopySites sites = CopyWorlds.sites(copy);
		once("arriving", () -> {
			player = join(server, Vec3.atBottomCenterOf(sites.arrival()));
			to(Vec3.atBottomCenterOf(sites.arrival()));
		});
		column(copy);
		ride();
		snow();
		bull(copy, sites);
		once("the end", () -> {
			server.getPlayerList().remove(player);
			player = null;
			forced.forEach(chunk -> level.setChunkForced(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z(), false));
		});
		helper.onEachTick(() -> {
			Step step = steps.peek();
			if (step == null) {
				helper.assertTrue(bugs.isEmpty(), bugs.size() + " things are wrong: " + String.join("; ", bugs));
				helper.succeed();
				return;
			}
			ticks++;
			if (player != null && channel != null) {
				read();
				player.connection.chunkSender.onChunkBatchReceivedByClient(64);
			}
			boolean done;
			try {
				done = step.act.getAsBoolean();
			} catch (RuntimeException | Error thrown) {
				thrown.printStackTrace();
				check(false, step.what + " threw " + thrown);
				done = true;
			}
			if (done) {
				steps.poll();
				ticks = 0;
			}
		});
	}
}
