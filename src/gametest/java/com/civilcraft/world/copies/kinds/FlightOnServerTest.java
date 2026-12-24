package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Tester;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.piece.FlightLand;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.BundlePacket;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.common.ClientboundDisconnectPacket;
import net.minecraft.network.protocol.common.ClientboundKeepAlivePacket;
import net.minecraft.network.protocol.common.ServerboundKeepAlivePacket;
import net.minecraft.network.protocol.game.ClientboundAddEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.protocol.game.ClientboundLevelParticlesPacket;
import net.minecraft.network.protocol.game.ClientboundPlayerPositionPacket;
import net.minecraft.network.protocol.game.ClientboundRemoveMobEffectPacket;
import net.minecraft.network.protocol.game.ClientboundSectionBlocksUpdatePacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.network.protocol.game.ClientboundUpdateAttributesPacket;
import net.minecraft.network.protocol.game.ClientboundUpdateMobEffectPacket;
import net.minecraft.network.protocol.game.ServerboundAcceptTeleportationPacket;
import net.minecraft.network.protocol.game.ServerboundClientTickEndPacket;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.network.protocol.game.ServerboundPlayerInputPacket;
import net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerCommonPacketListenerImpl;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * What only the beach of The First Flight does, on a running server and without a client: a jump is carried, a held one glides and never comes
 * down, a wall of sand lifts, behind a wall there is no wind, crouching comes down, the bar throws somebody to where the machine would land and
 * what is dropped drifts. The visitor moves by itself the way the game moves somebody, out of the packets it is sent. Runs only when
 * {@code CC_FLIGHT} is set.
 */
public class FlightOnServerTest {
	private static final String TAG = "[flight] ";

	private record Step(String what, BooleanSupplier act) {
	}

	private final Deque<Step> steps = new ArrayDeque<>();
	private final List<String> bugs = new ArrayList<>();
	private final Set<Long> forced = new HashSet<>();
	private final Map<BlockPos, BlockState> told = new HashMap<>();
	private int ticks, made, lines, sections, cheers;
	private final Map<String, Integer> seen = new TreeMap<>();
	private ServerLevel level;
	private FlightLand land;
	private ServerPlayer player;
	private EmbeddedChannel channel;
	private Headwind keeper;
	/** What the visitor's own game knows: where it is, how fast it goes, how heavy it is and which keys are down. */
	private Vec3 at = Vec3.ZERO, going = Vec3.ZERO;
	private double weight = 0.08, slip = 1, step = 0.6, pace = 0.1, highest, hit;
	private boolean ground, jump, shift, forward, moves;
	/** Whether it is the other game, which only knows speeds and how long somebody still falls slowly. */
	private boolean other;
	/** Whether the wind may drop. It does when a keeper is beaten, and another test may be doing just that. */
	private boolean drops;
	private int rest, landed, slowly;
	/** What the visitor has said and nobody has heard yet, and for how many ticks more its line is stuck. */
	private final List<Runnable> unheard = new ArrayList<>();
	private int stuck;
	private float yaw, pitch;

	private static void log(String line) {
		System.out.println(TAG + line);
	}

	private void check(boolean good, String line) {
		if (good) {
			log("ok " + line);
		} else {
			bugs.add(line);
			log("BUG " + line);
		}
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
				check(false, what + " took more than " + most + " ticks, at " + here());
				return true;
			}
			return false;
		}));
	}

	private void pause(int length) {
		steps.add(new Step("a pause", () -> ticks >= length));
	}

	private String here() {
		Vec3 m = land.measure(at);
		return String.format("%.1f down the wind, %.1f up, %.1f to the left", m.x, m.y, m.z);
	}

	private void load(Vec3 spot, int reach) {
		for (int cx = (int) Math.floor(spot.x) - reach >> 4; cx <= (int) Math.floor(spot.x) + reach >> 4; cx++) {
			for (int cz = (int) Math.floor(spot.z) - reach >> 4; cz <= (int) Math.floor(spot.z) + reach >> 4; cz++) {
				if (forced.add(ChunkPos.pack(cx, cz))) {
					level.getChunk(cx, cz);
					level.setChunkForced(cx, cz, true);
				}
			}
		}
	}

	/** Puts the visitor down somewhere, at rest and with no key held. */
	private void put(Vec3 spot, float looks) {
		load(spot, 24);
		at = spot;
		going = Vec3.ZERO;
		yaw = looks;
		pitch = 0;
		jump = shift = forward = false;
		ground = false;
		highest = -999;
		landed = 0;
		moves = true;
		player.teleportTo(level, spot.x, spot.y, spot.z, Set.of(), looks, 0, true);
		// Whatever lives on the beach would like to have a word in this too.
		player.getAbilities().invulnerable = true;
	}

	private void read() {
		for (Object out; (out = channel.readOutbound()) != null; ) {
			take(out);
		}
	}

	private void take(Object out) {
		seen.merge(out.getClass().getSimpleName(), 1, Integer::sum);
		switch (out) {
			case BundlePacket<?> bundle -> bundle.subPackets().forEach(this::take);
			case ClientboundAddEntityMotionPacket push when push.id() == player.getId() -> going = going.add(push.impulse());
			case ClientboundSetEntityMotionPacket set when set.id() == player.getId() -> going = set.movement();
			case ClientboundUpdateMobEffectPacket effect when effect.getEntityId() == player.getId() && effect.getEffect().equals(MobEffects.SLOW_FALLING) -> slowly = effect.getEffectDurationTicks();
			case ClientboundRemoveMobEffectPacket(int id, var effect) when id == player.getId() && effect.equals(MobEffects.SLOW_FALLING) -> slowly = 0;
			case ClientboundUpdateAttributesPacket all when all.getEntityId() == player.getId() -> {
				for (var each : all.getValues()) {
					double value = each.base();
					for (AttributeModifier modifier : each.modifiers()) {
						value += modifier.operation() == AttributeModifier.Operation.ADD_VALUE ? modifier.amount() : 0;
					}
					for (AttributeModifier modifier : each.modifiers()) {
						value *= modifier.operation() == AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL ? 1 + modifier.amount() : 1;
					}
					if (each.attribute().equals(Attributes.MOVEMENT_SPEED)) {
						pace = value;
					} else if (other) {
						continue;
					} else if (each.attribute().equals(Attributes.GRAVITY)) {
						weight = value;
					} else if (each.attribute().equals(Attributes.AIR_DRAG_MODIFIER)) {
						slip = value;
					} else if (each.attribute().equals(Attributes.STEP_HEIGHT)) {
						step = value;
					}
				}
			}
			case ClientboundPlayerPositionPacket place -> {
				if (place.relatives().isEmpty()) {
					at = place.change().position();
					going = place.change().deltaMovement();
				}
				player.connection.handleAcceptTeleportPacket(new ServerboundAcceptTeleportationPacket(place.id(), at.x, at.y, at.z, yaw, pitch));
			}
			case ClientboundAddEntityPacket add -> made++;
			case ClientboundKeepAlivePacket ask -> {
				player.connection.handleKeepAlive(new ServerboundKeepAlivePacket(ask.getId()));
				// It answers once a tick, however long that tick was, and that is not its line.
				set(ServerCommonPacketListenerImpl.class, player.connection, "latency", 0);
			}
			case ClientboundDisconnectPacket bye -> check(false, "it was thrown out: " + bye.reason().getString());
			case ClientboundLevelParticlesPacket dust -> lines++;
			case ClientboundSoundPacket sound when sound.getSound().value().location().getPath().equals("entity.villager.celebrate") -> cheers++;
			case ClientboundSectionBlocksUpdatePacket section -> {
				sections++;
				section.runUpdates((pos, state) -> told.put(pos.immutable(), state));
			}
			default -> {
			}
		}
	}

	/** One tick of the visitor's own game. */
	private void move() {
		if (!moves) {
			return;
		}
		if (rest > 0) {
			rest--;
		}
		if (ground && jump && rest == 0) {
			going = new Vec3(going.x, 0.42, going.z);
			rest = 10;
		}
		if (forward) {
			double push = (ground ? pace : 0.02) * 0.98 * (shift ? 0.3 : 1);
			going = going.add(-Math.sin(Math.toRadians(yaw)) * push, 0, Math.cos(Math.toRadians(yaw)) * push);
		}
		AABB box = AABB.ofSize(at.add(0, 0.9, 0), 0.6, 1.8, 0.6);
		Vec3 can = Entity.collideBoundingBox(player, going, box, level, List.of());
		boolean stopped = Math.abs(can.x - going.x) > 1e-7 || Math.abs(can.z - going.z) > 1e-7;
		if (stopped && ground) {
			Vec3 up = Entity.collideBoundingBox(player, new Vec3(0, step, 0), box, level, List.of()), over = Entity.collideBoundingBox(player, new Vec3(going.x, 0, going.z), box.move(up), level, List.of());
			if (over.horizontalDistanceSqr() > can.horizontalDistanceSqr() + 1e-6) {
				Vec3 down = Entity.collideBoundingBox(player, new Vec3(0, -up.y, 0), box.move(up).move(over), level, List.of());
				can = new Vec3(over.x, up.y + down.y, over.z);
			}
		}
		at = at.add(can);
		boolean was = ground;
		ground = going.y < 0 && can.y > going.y + 1e-7;
		if (ground && !was) {
			hit = going.y;
			landed++;
		}
		double vx = Math.abs(can.x - going.x) > 1e-7 ? 0 : going.x, vz = Math.abs(can.z - going.z) > 1e-7 ? 0 : going.z, vy = Math.abs(can.y - going.y) > 1e-7 ? 0 : going.y;
		double hold = ground ? 0.546 : 1 - 0.09 * slip;
		double heavy = slowly-- > 0 && vy <= 0 ? Math.min(weight, 0.01) : weight;
		going = new Vec3(vx * hold, (vy - heavy) * (1 - 0.02 * slip), vz * hold);
		highest = Math.max(highest, land.measure(at).y);
		Input keys = new Input(forward, false, false, false, jump, shift, false);
		ServerboundMovePlayerPacket is = new ServerboundMovePlayerPacket.PosRot(at.x, at.y, at.z, yaw, pitch, ground, stopped);
		unheard.add(() -> {
			player.connection.handlePlayerInput(new ServerboundPlayerInputPacket(keys));
			player.setShiftKeyDown(keys.shift());
			player.connection.handleMovePlayer(is);
			player.connection.handleClientTickEnd(ServerboundClientTickEndPacket.INSTANCE);
		});
		if (stuck > 0) {
			stuck--;
		} else {
			unheard.forEach(Runnable::run);
			unheard.clear();
		}
	}

	private static void set(Class<?> in, Object of, String name, Object to) {
		try {
			Field field = in.getDeclaredField(name);
			field.setAccessible(true);
			field.set(of, to);
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	private static Object field(Object of, String name) {
		try {
			Field field = of.getClass().getDeclaredField(name);
			field.setAccessible(true);
			return field.get(of);
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	@GameTest(maxTicks = 30000)
	public void theWindCarriesWhoeverLeavesTheGround(GameTestHelper helper) {
		if (System.getenv("CC_FLIGHT") == null) {
			helper.succeed();
			return;
		}
		MinecraftServer server = helper.getLevel().getServer();
		Copy copy = Copies.byLabel("F12");
		double[] kept = new double[4];
		Entity[] thing = new Entity[2];
		BlockPos[] bar = new BlockPos[1];
		once("opening", () -> {
			level = CopyWorlds.level(copy);
			CopySites sites = CopyWorlds.sites(copy);
			try {
				Field last = FirstFlight.class.getDeclaredField("land");
				last.setAccessible(true);
				land = (FlightLand) last.get(null);
			} catch (ReflectiveOperationException e) {
				throw new IllegalStateException(e);
			}
			log("machine at " + land.x + " " + land.z + ", arrival " + sites.arrival() + ", subject " + sites.subject() + ", thin point " + sites.thinPoint() + ", post " + sites.post());
			player = join(server, Vec3.atBottomCenterOf(sites.arrival()));
			put(Vec3.atBottomCenterOf(sites.arrival()), 180);
			moves = false;
		});
		until("waking up", 80, () -> OneGust.of(level) != null);
		pause(70);
		once("arriving", () -> {
			check(!seen.containsKey("ClientboundAddEntityMotionPacket"), "nobody is pushed while their game still draws the land");
			player.connection.handleAcceptPlayerLoad(new ServerboundPlayerLoadedPacket());
			moves = true;
		});
		pause(30);
		carried(kept);
		once("behind a wall", () -> {
			Vec3 spot = land.spot(-140, 0, 60);
			load(spot, 20);
			for (BlockPos each : BlockPos.betweenClosed(BlockPos.containing(spot.add(-2, 0, 2)), BlockPos.containing(spot.add(2, 8, 2)))) {
				level.setBlock(each, Blocks.STONE.defaultBlockState(), 3);
			}
			put(spot, 180);
			kept[0] = land.measure(at).x;
		});
		pause(10);
		once("behind a wall", () -> jump = true);
		pause(3);
		once("behind a wall", () -> jump = false);
		until("a tap behind a wall", 200, () -> ground);
		once("behind a wall", () -> {
			double along = land.measure(at).x - kept[0];
			check(along < 5, "behind a wall a tap goes only " + along);
		});
		walked(kept);
		thrown(kept, bar);
		blownOut(kept);
		// What is loose.
		once("things", () -> {
			put(land.spot(-150, 0, 80), 180);
			ItemEntity item = new ItemEntity(level, at.x + 2, at.y + 1.4, at.z, new ItemStack(Items.STONE));
			item.setDeltaMovement(Vec3.ZERO);
			item.setNeverPickUp();
			level.addFreshEntity(item);
			thing[0] = item;
			kept[0] = item.getZ();
			thing[1] = FallingBlockEntity.fall(level, BlockPos.containing(at.add(-3, 12, 0)), Blocks.SAND.defaultBlockState());
			kept[1] = thing[1].getZ();
		});
		pause(60);
		once("things", () -> {
			check(kept[0] - thing[0].getZ() > 3, "what was dropped has drifted " + (kept[0] - thing[0].getZ()) + " and hangs " + (thing[0].getY() - FlightLand.BASE - 1) + " up");
			check(kept[1] - thing[1].getZ() > 2, "sand drifts " + (kept[1] - thing[1].getZ()) + " as it falls");
		});
		pause(60);
		once("things", () -> {
			check(thing[0].onGround() && !thing[0].isNoGravity(), "and then it lies");
			thing[0].discard();
		});
		// What is only shown.
		once("the bird", () -> {
			put(land.spot(-60, 0, 60), 180);
			load(land.spot(0, 0, 60), 130);
		});
		pause(20);
		once("the bird", () -> {
			told.clear();
			sections = 0;
			FlightSight.bird(player);
		});
		pause(8);
		once("the bird", () -> {
			long shade = told.values().stream().filter(state -> state.is(Blk.of("cc:flight_shade").getBlock())).count();
			check(sections > 8 && shade > 500, "the shadow is a bird in " + sections + " packets, " + told.size() + " blocks of it are another colour and " + shade + " are dark");
		});
		pause(32);
		// Nobody has to stand still for it.
		once("the bird", () -> put(land.spot(-20, 0, 96), 180));
		pause(80);
		once("the bird", () -> {
			long wrong = told.entrySet().stream().filter(each -> level.getBlockState(each.getKey()) != each.getValue()).count();
			check(wrong == 0, "and then the sand is itself again but for " + wrong + " blocks");
		});
		// For one second the machine is up there.
		once("the second", () -> {
			told.clear();
			sections = 0;
			drops = true;
			FlightSight.aloft(player);
			OneGust.of(level).still(FlightSight.SECOND);
		});
		pause(6);
		once("the second", () -> {
			long shade = told.values().stream().filter(state -> state.is(Blk.of("cc:flight_shade").getBlock())).count();
			check(sections > 8 && told.size() > 500 && shade == 0, "for one second there is no shadow under it, " + told.size() + " blocks of sand are in the light and " + shade + " are not");
			check(OneGust.of(level).isStill(), "and the wind is still");
		});
		pause(30);
		once("the second", () -> {
			long wrong = told.entrySet().stream().filter(each -> level.getBlockState(each.getKey()) != each.getValue()).count();
			check(wrong == 0 && !OneGust.of(level).isStill(), "and then it is back and the wind as well, but for " + wrong + " blocks");
			drops = false;
		});
		once("two people", () -> FlightSight.cheer(player, land));
		pause(60);
		once("two people", () -> {
			check(cheers == 4, "two people have cheered " + cheers + " times");
			long people = level.getEntities(player, player.getBoundingBox().inflate(60), each -> each instanceof net.minecraft.world.entity.npc.villager.AbstractVillager).size();
			check(people == 0, "and there are " + people + " of them");
		});
		once("the nests", () -> {
			int eggs = 0, good = 0;
			for (BlockPos nest : land.nests().subList(0, 5)) {
				load(Vec3.atCenterOf(nest), 12);
				int ores = 0;
				for (BlockPos each : BlockPos.betweenClosed(nest.offset(-3, -1, -3), nest.offset(3, 2, 3))) {
					ores += level.getBlockState(each).is(Blk.of("cc:flight_barbsilver_ore").getBlock()) || level.getBlockState(each).is(Blk.of("cc:flight_quillstone_ore").getBlock()) ? 1 : 0;
				}
				eggs += ores;
				good += ores >= 4 ? 1 : 0;
			}
			check(good == 5, eggs + " lumps of ore in five nests, " + good + " of them full");
		});
		// The wind sock over the keeper's place takes whoever steps in through and out at the other end.
		once("the sock", () -> {
			BlockPos in = BlockPos.containing(land.spot(FlightLand.LAIR.c() - 39, 38, FlightLand.LAIR.s()));
			load(Vec3.atCenterOf(in), 60);
			while (level.getBlockState(in.below()).getCollisionShape(level, in.below()).isEmpty() && in.getY() > FlightLand.BASE) {
				in = in.below();
			}
			put(Vec3.atBottomCenterOf(in), 180);
			kept[0] = land.measure(at).y;
			log("stands in the sock at " + here());
		});
		steps.add(new Step("the sock", () -> ticks > 500 || land.measure(at).x > FlightLand.LAIR.c() - 4));
		once("the sock", () -> check(land.measure(at).x > FlightLand.LAIR.c() - 4 && kept[0] > 28, "nobody has touched a key and the sock has blown them out to " + here()));
		once("what it costs", this::cost);
		// The keeper, from behind and from in front.
		once("the keeper", () -> {
			CopySites.Placed place = CopyWorlds.sites(copy).nearestBossPlace(at.x, at.z);
			BlockPos lair = place.zone("boss");
			load(Vec3.atCenterOf(lair), 50);
			put(Vec3.atBottomCenterOf(lair).add(0, 0, -6), 0);
			keeper = (Headwind) copy.boss(level, Vec3.atBottomCenterOf(lair), 1);
			keeper.start();
		});
		until("reading about the keeper", 500, () -> {
			return !keeper.boss().isInvulnerable() && field(keeper, "does").toString().equals("BLOWS") && ticks > 80;
		});
		once("the keeper", () -> {
			float whole = keeper.boss().getHealth();
			moves = false;
			Vec3 faces = (Vec3) field(keeper, "faces"), from = keeper.boss().position();
			// Behind it nothing meets it.
			stand(from.subtract(faces.scale(3)), faces, true);
			Damage.deal(keeper.boss(), player, Hit.melee(Vitals.maxHp(keeper.boss()) * 0.1).ignoringIFrames());
			float behind = keeper.boss().getHealth();
			check(behind >= whole - 0.01, "a blow from behind goes through, " + whole + " to " + behind);
			stand(from.add(faces.scale(3)), faces.scale(-1), false);
			Damage.deal(keeper.boss(), player, Hit.melee(Vitals.maxHp(keeper.boss()) * 0.1).ignoringIFrames());
			float still = keeper.boss().getHealth();
			check(still >= behind - 0.01, "one from somebody who stands still as well");
			stand(from.add(faces.scale(3)), faces.scale(-1), true);
			log("the keeper " + field(keeper, "does") + " since " + field(keeper, "since") + " and faces " + faces + ", the visitor is at " + player.position().subtract(from) + " and looks " + player.getLookAngle() + ", keys " + player.getLastClientInput() + ", alive " + keeper.boss().isAlive() + " " + player.isAlive());
			Damage.deal(keeper.boss(), player, Hit.melee(Vitals.maxHp(keeper.boss()) * 0.1).ignoringIFrames());
			float front = keeper.boss().getHealth();
			check(front < still - 0.5, "one from in front and into it takes " + (still - front) + " of " + keeper.boss().getMaxHealth());
			keeper.stop("&7Enough.");
			moves = true;
		});
		// And all of it once more as somebody on the other game.
		once("the other game", () -> {
			try {
				Method toggle = Viewers.class.getDeclaredMethod("togglePreview", ServerPlayer.class);
				toggle.setAccessible(true);
				toggle.invoke(null, player);
			} catch (ReflectiveOperationException e) {
				throw new IllegalStateException(e);
			}
			other = true;
			weight = 0.08;
			slip = 1;
			step = 0.6;
			log("and now as somebody on the other game");
			put(land.spot(-170, 0, 0), 180);
		});
		pause(30);
		carried(kept);
		walked(kept);
		thrown(kept, bar);
		blownOut(kept);

		helper.onEachTick(() -> {
			if (steps.isEmpty()) {
				if (player != null) {
					server.getPlayerList().remove(player);
					player = null;
					forced.forEach(chunk -> level.setChunkForced(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z(), false));
				}
				log(bugs.isEmpty() ? "all of it works" : bugs.size() + " BUGS: " + bugs);
				if (bugs.isEmpty()) {
					helper.succeed();
				} else {
					helper.fail(net.minecraft.network.chat.Component.literal(bugs.toString()));
				}
				return;
			}
			Step now = steps.peek();
			ticks++;
			OneGust gust = level == null ? null : OneGust.of(level);
			if (gust != null && !drops) {
				set(OneGust.class, gust, "stillUntil", 0L);
			}
			if (player != null) {
				player.connection.chunkSender.onChunkBatchReceivedByClient(64);
				read();
				move();
				// Nobody else does this for a line that is not a real one.
				player.connection.tick();
			}
			boolean done;
			try {
				done = now.act.getAsBoolean();
			} catch (RuntimeException | Error thrown) {
				thrown.printStackTrace();
				check(false, now.what + " threw " + thrown);
				done = true;
			}
			if (done) {
				steps.poll();
				ticks = 0;
			}
		});
	}

	/** A tap, a jump that is held and the way up the big dune. */
	private void carried(double[] kept) {
		once("a tap", () -> {
			log("its game was told " + seen + ", the server has it at " + player.position() + " on ground " + player.onGround() + ", connected " + channel.isOpen());
			check(other || step > 1, "a block of sand is a step here, " + step + ", the server says " + player.getAttributeValue(Attributes.STEP_HEIGHT));
			kept[0] = land.measure(at).x;
			highest = -999;
			landed = 0;
			jump = true;
		});
		pause(3);
		once("letting go", () -> jump = false);
		until("coming down from a tap", 160, () -> ground);
		once("a tap", () -> {
			double along = land.measure(at).x - kept[0];
			check(highest > 1.2 && highest < 5.5, "a tap goes " + highest + " up");
			check(along > 10 && along < 45, "and " + along + " down the wind");
			check(hit > -0.2, "and comes down at " + hit);
			check(lines > 10, lines + " lines of sand were blown past");
		});
		pause(20);
		once("holding on", () -> {
			put(land.spot(-150, 0, -60), 180);
			landed = 0;
			jump = true;
		});
		pause(60);
		once("holding on", () -> stuck = 14);
		pause(240);
		once("holding on", () -> {
			Vec3 m = land.measure(at);
			check(landed <= 1, "whoever holds on touches the ground " + landed + " times in 300 ticks");
			check(m.x > -50, "and is at " + here());
			check(highest > 4.5 && highest < 40, "and was " + highest + " up");
			jump = false;
			shift = true;
		});
		until("crouching", 60, () -> ground);
		once("a wall of sand", () -> {
			put(land.spot(84, 0, 120), 180);
			jump = true;
		});
		until("going up the big dune", 700, () -> land.measure(at).y > 110);
		once("over the top", () -> log("over the edge of the big dune at " + here()));
		pause(60);
		once("over the top", () -> check(land.measure(at).y > 90, "and is still " + here()));
	}

	/** A hundred ticks against the wind and a hundred with it. */
	private void walked(double[] kept) {
		once("walking into it", () -> {
			put(land.spot(-120, 0, -90), 0);
			forward = true;
			kept[0] = land.measure(at).x;
		});
		pause(100);
		once("walking into it", () -> {
			kept[1] = kept[0] - land.measure(at).x;
			check(kept[1] > 12, "a hundred ticks into the wind are " + kept[1] + " blocks");
			put(land.spot(-120, 0, -90), 180);
			forward = true;
		});
		pause(100);
		once("walking with it", () -> {
			double with = land.measure(at).x - kept[0];
			check(with > kept[1] * 1.08, "and with it " + with);
		});
	}

	/** Holding on to the bar until the machine heaves, and where that ends. */
	private void thrown(double[] kept, BlockPos[] bar) {
		once("the bar", () -> {
			Vec3 near = land.spot(-19.5, 18, 26);
			load(near, 40);
			for (BlockPos each : BlockPos.betweenClosed(BlockPos.containing(near.add(-6, -8, -6)), BlockPos.containing(near.add(6, 8, 6)))) {
				if (Rigging.isGrip(level.getBlockState(each)) && level.getBlockState(each.north()).getCollisionShape(level, each.north()).isEmpty()) {
					bar[0] = each.immutable();
				}
			}
			check(bar[0] != null, "there is a bar on the wing");
			if (bar[0] == null) {
				return;
			}
			// Behind it, on the wing.
			BlockPos stand = bar[0].north(2);
			while (level.getBlockState(stand.below()).getCollisionShape(level, stand.below()).isEmpty() && stand.getY() > FlightLand.BASE) {
				stand = stand.below();
			}
			put(Vec3.atBottomCenterOf(stand), 0);
			shift = true;
			UseBlockCallback.EVENT.invoker().interact(player, level, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(bar[0]), net.minecraft.core.Direction.UP, bar[0], false));
			log("holds the bar at " + here());
		});
		until("waiting for the heave", OneGust.HEAVE + 40, () -> going.length() > 2);
		once("thrown", () -> {
			landed = 0;
			log("it threw at " + going);
		});
		// Nobody lets go of a key in no time.
		steps.add(new Step("flying with bent knees", () -> {
			load(at.add(going.scale(14)), 34);
			return ticks >= 12;
		}));
		once("thrown", () -> shift = false);
		steps.add(new Step("flying", () -> {
			if (ticks == 20) {
				// So much new land comes in that something always gets stuck for a moment.
				stuck = 14;
			}
			load(at.add(going.scale(14)), 34);
			return ground && ticks > 10 || ticks > 700;
		}));
		once("thrown", () -> {
			Vec3 m = land.measure(at);
			check(Math.abs(m.x - FlightLand.LANDS) < 60 && Math.abs(m.z) < 90, "the machine throws to " + here());
			check(hit > -0.3, "and it comes down at " + hit);
			check(player.getAttributeValue(Attributes.FALL_DAMAGE_MULTIPLIER) == 0 && player.fallDistance < 3, "and nobody is hurt by that, " + player.fallDistance + " of the fall count");
		});
	}

	/** Somebody has fallen into the ring at the landing, first half way and without a key held, then all the way down on bent knees. */
	private void blownOut(double[] kept) {
		once("the ring", () -> put(land.spot(FlightLand.LANDS + 3.9, -6, 0.5), 180));
		until("coming out of the ring", 160, () -> land.measure(at).y > 0.2);
		once("the ring", () -> log("is out of the ring without a key, at " + here()));
		once("the bottom of the ring", () -> {
			BlockPos in = BlockPos.containing(land.spot(FlightLand.LANDS + 3.9, -1, 0.5));
			while (level.getBlockState(in.below()).getCollisionShape(level, in.below()).isEmpty() && in.getY() > level.getMinY()) {
				in = in.below();
			}
			put(Vec3.atBottomCenterOf(in), 180);
			shift = true;
			kept[0] = land.measure(at).y;
		});
		pause(10);
		once("the bottom of the ring", () -> {
			check(ground && kept[0] < -20, "stands at the bottom of the ring, " + kept[0]);
			shift = false;
			jump = true;
		});
		until("coming up from the bottom of the ring", 400, () -> land.measure(at).y > 0.2);
		once("the bottom of the ring", () -> log("is up again at " + here()));
	}

	/** Puts the visitor somewhere looking a way, with the key for going there held or not. */
	private void stand(Vec3 spot, Vec3 looks, boolean goes) {
		float turned = (float) Math.toDegrees(Math.atan2(-looks.x, looks.z));
		player.teleportTo(level, spot.x, spot.y, spot.z, Set.of(), turned, 0, true);
		player.setKnownMovement(goes ? looks.scale(0.1) : Vec3.ZERO);
		player.connection.handlePlayerInput(new ServerboundPlayerInputPacket(new Input(goes, false, false, false, false, false, false)));
	}

	/** How long a tick of the wind takes with one person out on the beach, over one whole round of the machine. */
	private void cost() {
		try {
			Method tick = OneGust.class.getDeclaredMethod("tick");
			tick.setAccessible(true);
			OneGust gust = OneGust.of(level);
			put(land.spot(60, 0, 100), 180);
			long all = 0;
			long[] each = new long[600];
			for (int i = 0; i < 1200; i++) {
				long from = System.nanoTime();
				tick.invoke(gust);
				long took = System.nanoTime() - from;
				if (i >= 600) {
					all += took;
					each[i - 600] = took / 1000;
				}
				channel.releaseOutbound();
			}
			java.util.Arrays.sort(each);
			check(all / 600_000 < 600, "a tick of the wind takes " + all / 600_000 + " microseconds, " + each[594] + " in one of a hundred and " + each[599] + " at the most");
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	private ServerPlayer join(MinecraftServer server, Vec3 spot) {
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "flight-visitor"), false);
		ServerPlayer visitor = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		channel = new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, visitor, cookie);
		visitor.teleportTo(level, spot.x, spot.y, spot.z, Set.of(), 0, 0, true);
		visitor.setGameMode(GameType.SURVIVAL);
		Tester.set(visitor.getUUID(), true);
		return visitor;
	}
}
