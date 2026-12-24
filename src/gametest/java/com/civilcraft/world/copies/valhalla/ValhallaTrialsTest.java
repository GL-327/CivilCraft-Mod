package com.civilcraft.world.copies.valhalla;

import com.civilcraft.core.config.Config;
import com.civilcraft.items.ability.mjolnir.Hammer;
import com.civilcraft.items.ability.mjolnir.Mjolnir;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.State;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Where;
import com.civilcraft.world.copies.piece.Rect;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.copies.valhalla.Trials.Progress;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * The trials of Valhalla without a client, in a small hall built by hand in the End: each trial passed and failed, the order
 * rule, the whole chain and the lift of the hammer. Counts are a second long here. Test players join in the End only.
 */
public class ValhallaTrialsTest {
	private static final int BASE = 200;

	private record Hall(ServerLevel level, BlockPos origin, SetPiece piece) {
		BlockPos zone(String name) {
			return piece.zone(name);
		}
	}

	/** One test that runs every scenario one after another: they share the hall's spots and the config, so they must not overlap. */
	@GameTest(maxTicks = 100)
	public void theTrialsOfValhalla(GameTestHelper helper) {
		// The wolves are made first and given a few ticks to settle into their chunk, so a lookup by area finds them.
		Hall first = hall(helper);
		Mob live = spawn(first, EntityTypes.WOLF, first.zone(Zones.WOLF), Clues.WOLF_TAG);
		Mob doomed = spawn(first, EntityTypes.WOLF, first.zone(Zones.WOLF).east(7), Clues.WOLF_TAG);
		// Somebody has to stand by them or the hall takes its mobs away again.
		ServerPlayer watcher = player(helper, "vt-watch", first.zone(Zones.WOLF).west(3), Trials.COUNT);
		helper.runAfterDelay(10, () -> {
			courageNeedsALongFallIntoThePool(helper);
			aLongFallThatMissesThePoolIsATry(helper);
			theRavenIsMadeAndFacesWhoeverIsNear(helper);
			theTwoFightersAreMadeAndFallAndGetUp(helper);
			mercyNeedsMeatAndALiveWolf(helper, doomed);
			patienceNeedsStillnessByTheRaven(helper);
			strengthNeedsAShieldAndNoBlow(helper);
			honestyNeedsThePurseInTheBowl(helper);
			givingTakesLevelsOnlyWhenTheyAreEnough(helper);
			theChainRunsInOrderAndALaterEventDoesNothing(helper);
			theHammerLiesOnTheHallsPodiumAndOnlyTheWorthyLiftIt(helper);
			live.discard();
			doomed.discard();
			force(first, false);
			watcher.level().getServer().getPlayerList().remove(watcher);
			helper.succeed();
		});
	}

	/** Keeps every chunk the hall's spots are in loaded, so a mob placed there stays found. */
	private static void force(Hall hall, boolean on) {
		for (BlockPos zone : hall.piece().zones().values()) {
			hall.level().setChunkForced(zone.getX() >> 4, zone.getZ() >> 4, on);
		}
	}

	private static Hall hall(GameTestHelper helper) {
		ServerLevel level = helper.getLevel().getServer().getLevel(Level.END);
		BlockPos o = helper.absolutePos(BlockPos.ZERO);
		SetPiece.Builder b = SetPiece.at("trials-test", o.getX(), o.getZ(), BASE).add(new Rect(o.getX(), o.getZ(), 90, 90));
		b.zone(Zones.SUBJECT, 0, 1, 0).zone(Zones.THIN, 1, 1, 0).zone(Zones.POST, 2, 1, 0).zone(Zones.DOOR, 3, 1, 0).zone(Zones.LEAP_EDGE, 0, 30, -10)
			.zone(Zones.LEAP_POOL, 0, 0, 10).zone(Zones.WOLF, -10, 1, 0).zone(Zones.RAVEN, 10, 1, 0).zone(Zones.PAIR, 0, 1, -20).zone(Zones.TABLE, 20, 1, 0)
			.zone(Zones.BOWL, 20, 1, 6).zone(Zones.WELL, 20, 1, 12).zone(Zones.PODIUM, -20, 1, -20);
		for (int i = 1; i <= Zones.RUNES; i++) {
			b.zone(Zones.rune(i), -20 + i, 1, 20);
		}
		SetPiece piece = b.build();
		Zones.set(piece);
		Hall made = new Hall(level, o, piece);
		force(made, true);
		TrialWorld.hallOverride = l -> l == level;
		Config c = Config.get();
		c.valhallaTrials = true;
		c.valhallaLeapFall = 15;
		c.valhallaMercySeconds = 1;
		c.valhallaPatienceSeconds = 1;
		c.valhallaShieldSeconds = 1;
		c.valhallaShieldGapSeconds = 0.1;
		c.valhallaWellLevels = 10;
		return made;
	}

	private static void done(GameTestHelper helper, Hall hall, ServerPlayer... players) {
		for (ServerPlayer p : players) {
			p.level().getServer().getPlayerList().remove(p);
		}
		TrialWorld.hallOverride = null;
		TrialWorld.blocking = ServerPlayer::isBlocking;
		TrialWorld.swimming = ServerPlayer::isInWater;
		Zones.set(null);
		Config c = new Config();
		Config.get().valhallaLeapFall = c.valhallaLeapFall;
		Config.get().valhallaMercySeconds = c.valhallaMercySeconds;
		Config.get().valhallaPatienceSeconds = c.valhallaPatienceSeconds;
		Config.get().valhallaShieldSeconds = c.valhallaShieldSeconds;
		Config.get().valhallaShieldGapSeconds = c.valhallaShieldGapSeconds;
		Config.get().valhallaWellLevels = c.valhallaWellLevels;
	}

	private static ServerPlayer player(GameTestHelper helper, String name, BlockPos at, int stage) {
		MinecraftServer server = helper.getLevel().getServer();
		ServerLevel end = server.getLevel(Level.END);
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), name), false);
		ServerPlayer player = new ServerPlayer(server, end, cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, player, cookie);
		player.teleportTo(end, at.getX() + 0.5, at.getY(), at.getZ() + 0.5, Set.of(), 0, 0, true);
		player.setGameMode(GameType.SURVIVAL);
		Trials.set(TrialWorld.progress(player), stage);
		return player;
	}

	private static Progress p(ServerPlayer player) {
		return TrialWorld.progress(player);
	}

	private static void steps(ServerPlayer player, int n) {
		for (int i = 0; i < n; i++) {
			TrialWorld.step(player);
		}
	}

	private static Mob spawn(Hall hall, net.minecraft.world.entity.EntityType<? extends Mob> type, BlockPos at, String tag) {
		hall.level().getChunk(at);
		Mob mob = type.create(hall.level(), EntitySpawnReason.COMMAND);
		mob.setNoAi(true);
		mob.addTag(tag);
		mob.setPos(Vec3.atBottomCenterOf(at));
		if (!hall.level().addFreshEntity(mob)) {
			throw new IllegalStateException("The test mob did not spawn");
		}
		return mob;
	}

	private static BlockPos near(BlockPos zone, int dx, int dz) {
		return zone.offset(dx, 0, dz);
	}

	/** Water in a glass box round the pool zone. */
	private static void pool(Hall hall) {
		BlockPos z = hall.zone(Zones.LEAP_POOL);
		for (int x = -4; x <= 4; x++) {
			for (int y = -5; y <= 1; y++) {
				for (int dz = -4; dz <= 4; dz++) {
					boolean wall = Math.abs(x) == 4 || Math.abs(dz) == 4 || y == -5;
					BlockPos at = z.offset(x, y, dz);
					hall.level().getChunk(at);
					hall.level().setBlock(at, wall ? Blocks.GLASS.defaultBlockState() : y <= 0 ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState(), 2);
				}
			}
		}
	}

	private static void dive(Hall hall, ServerPlayer player, double fall) {
		BlockPos z = hall.zone(Zones.LEAP_POOL);
		player.teleportTo(hall.level(), z.getX() + 0.5, z.getY() + 25, z.getZ() + 0.5, Set.of(), 0, 0, true);
		player.fallDistance = fall;
		TrialWorld.swimming = pl -> false;
		TrialWorld.step(player);
		player.teleportTo(hall.level(), z.getX() + 0.5, z.getY() - 1, z.getZ() + 0.5, Set.of(), 0, 0, true);
		TrialWorld.swimming = pl -> true;
		TrialWorld.step(player);
		TrialWorld.swimming = ServerPlayer::isInWater;
	}

	private static void courageNeedsALongFallIntoThePool(GameTestHelper helper) {
		Hall hall = hall(helper);
		pool(hall);
		ServerPlayer low = player(helper, "vt-low", hall.zone(Zones.RAVEN), 0);
		ServerPlayer high = player(helper, "vt-high", hall.zone(Zones.RAVEN), 0);
		dive(hall, low, 6);
		helper.assertTrue(p(low).stage == 0 && p(low).retryAt > 0, "A short drop was not a failed try");
		dive(hall, high, 24);
		helper.assertTrue(p(high).stage == 1, "A long fall into the pool did not pass courage");
		done(helper, hall, low, high);
	}

	private static void aLongFallThatMissesThePoolIsATry(GameTestHelper helper) {
		Hall hall = hall(helper);
		pool(hall);
		BlockPos z = hall.zone(Zones.LEAP_POOL);
		ServerPlayer miss = player(helper, "vt-miss", hall.zone(Zones.RAVEN), 0);
		// Falls 24 blocks and lands on the ground, ten blocks from the water.
		miss.teleportTo(hall.level(), z.getX() + 10.5, z.getY() + 25, z.getZ() + 0.5, Set.of(), 0, 0, true);
		miss.fallDistance = 24;
		TrialWorld.swimming = pl -> false;
		miss.setOnGround(false);
		TrialWorld.step(miss);
		miss.setOnGround(true);
		TrialWorld.step(miss);
		TrialWorld.swimming = ServerPlayer::isInWater;
		helper.assertTrue(p(miss).stage == 0 && p(miss).retryAt > 0, "A long fall onto a floor was not a failed try");
		done(helper, hall, miss);
	}

	private static void theRavenIsMadeAndFacesWhoeverIsNear(GameTestHelper helper) {
		Hall hall = hall(helper);
		BlockPos at = hall.zone(Zones.RAVEN);
		ServerPlayer guest = player(helper, "vt-raven-guest", near(at, 3, 0), 2);
		Clues.sync();
		java.util.List<Mob> found = hall.level().getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(at).inflate(5), m -> m.entityTags().contains(Clues.RAVEN_TAG));
		helper.assertTrue(found.size() == 1, "There was not one raven on its post: " + found.size());
		Mob raven = found.getFirst();
		Clues.turnRaven();
		float east = Math.abs(net.minecraft.util.Mth.wrapDegrees(raven.getYRot() - (-90f)));
		helper.assertTrue(east < 5, "The raven did not turn to the one on its east: " + raven.getYRot());
		guest.teleportTo(hall.level(), at.getX() + 0.5, at.getY(), at.getZ() + 3.5, Set.of(), 0, 0, true);
		Clues.turnRaven();
		helper.assertTrue(Math.abs(net.minecraft.util.Mth.wrapDegrees(raven.getYRot())) < 5, "And then to the one on its south: " + raven.getYRot());
		helper.assertTrue(raven.isNoAi() && AttackEntityCallback.EVENT.invoker().interact(guest, hall.level(), InteractionHand.MAIN_HAND, raven, null)
			== net.minecraft.world.InteractionResult.FAIL, "A blow at the raven landed");
		raven.discard();
		done(helper, hall, guest);
	}

	private static void theTwoFightersAreMadeAndFallAndGetUp(GameTestHelper helper) {
		Hall hall = hall(helper);
		BlockPos at = hall.zone(Zones.PAIR);
		ServerPlayer watcher = player(helper, "vt-yard", near(at, 8, 0), 3);
		boolean crouched = false;
		java.util.List<Mob> pair = java.util.List.of();
		for (int i = 0; i < 18; i++) {
			Clues.sync();
			pair = hall.level().getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(at).inflate(6), m -> m.entityTags().contains(Clues.FIGHTER_TAG));
			helper.assertTrue(pair.size() == 2, "The yard did not have two fighters: " + pair.size());
			crouched |= pair.stream().anyMatch(Mob::isShiftKeyDown);
		}
		helper.assertTrue(crouched, "Neither fighter ever went down");
		helper.assertTrue(pair.stream().map(m -> m.getType()).distinct().count() == 2 || pair.getFirst().getType() == EntityTypes.VINDICATOR, "The two were not different");
		pair.forEach(Mob::discard);
		done(helper, hall, watcher);
	}

	private static void mercyNeedsMeatAndALiveWolf(GameTestHelper helper, Mob doomed) {
		Hall hall = hall(helper);
		ServerPlayer kind = player(helper, "vt-kind", near(hall.zone(Zones.WOLF), 2, 0), 1);
		ServerPlayer cruel = player(helper, "vt-cruel", near(hall.zone(Zones.WOLF), -2, 0), 1);
		{
			helper.assertTrue(!TrialWorld.feed(kind, new ItemStack(Items.BREAD)), "Bread fed the wolf");
			ItemStack beef = new ItemStack(Items.COOKED_BEEF, 2);
			helper.assertTrue(TrialWorld.feed(kind, beef) && beef.getCount() == 1, "Cooked meat was not taken");
			steps(kind, 25);
			helper.assertTrue(p(kind).stage == 2, "A fed wolf left alive for the time did not pass mercy: stage " + p(kind).stage + " counter " + p(kind).counter + " flag " + p(kind).flag + " alive " + Clues.wolfAlive(hall.level()) + " zone " + hall.zone(Zones.WOLF) + " at " + kind.blockPosition() + " retry " + p(kind).retryAt + " now " + TrialWorld.now(kind));
			TrialWorld.feed(cruel, new ItemStack(Items.COOKED_BEEF));
			doomed.kill(hall.level());
			helper.assertTrue(p(cruel).stage == 1 && !p(cruel).flag && p(cruel).retryAt > 0, "A dead wolf was not a failed try");
			done(helper, hall, kind, cruel);
		}
	}

	private static void patienceNeedsStillnessByTheRaven(GameTestHelper helper) {
		Hall hall = hall(helper);
		ServerPlayer calm = player(helper, "vt-calm", near(hall.zone(Zones.RAVEN), 2, 0), 2);
		ServerPlayer rest = player(helper, "vt-restless", near(hall.zone(Zones.RAVEN), -2, 0), 2);
		ServerPlayer far = player(helper, "vt-far", near(hall.zone(Zones.RAVEN), 30, 0), 2);
		{
			steps(calm, 25);
			helper.assertTrue(p(calm).stage == 3, "Standing still by the raven did not pass patience");
			steps(rest, 5);
			TrialWorld.acted(rest);
			TrialWorld.step(rest);
			helper.assertTrue(p(rest).stage == 2 && p(rest).counter == 0 && p(rest).retryAt > 0, "Using an item did not fail it");
			steps(far, 50);
			helper.assertTrue(p(far).stage == 2 && p(far).counter == 0, "Standing far from the raven counted");
			done(helper, hall, calm, rest, far);
		}
	}

	private static void strengthNeedsAShieldAndNoBlow(GameTestHelper helper) {
		Hall hall = hall(helper);
		ServerPlayer guard = player(helper, "vt-guard", hall.zone(Zones.PAIR), 3);
		ServerPlayer brawl = player(helper, "vt-brawl", hall.zone(Zones.PAIR), 3);
		ServerPlayer drop = player(helper, "vt-drop", hall.zone(Zones.PAIR), 3);
		Mob fighter = spawn(hall, EntityTypes.VINDICATOR, hall.zone(Zones.PAIR), Clues.FIGHTER_TAG);
		{
			TrialWorld.blocking = pl -> true;
			steps(guard, 25);
			helper.assertTrue(p(guard).stage == 4, "A raised shield between the pair did not pass strength");
			steps(brawl, 5);
			AttackEntityCallback.EVENT.invoker().interact(brawl, hall.level(), InteractionHand.MAIN_HAND, fighter, null);
			helper.assertTrue(p(brawl).stage == 3 && p(brawl).counter == 0 && p(brawl).retryAt > 0, "A blow at a fighter did not fail it");
			steps(drop, 5);
			TrialWorld.blocking = pl -> false;
			steps(drop, 10);
			helper.assertTrue(p(drop).stage == 3 && p(drop).retryAt > 0, "A lowered shield for too long did not fail it");
			fighter.discard();
			done(helper, hall, guard, brawl, drop);
		}
	}

	private static void honestyNeedsThePurseInTheBowl(GameTestHelper helper) {
		Hall hall = hall(helper);
		BlockPos table = hall.zone(Zones.TABLE);
		BlockPos bowl = hall.zone(Zones.BOWL);
		ServerPlayer honest = player(helper, "vt-honest", table.above(), 4);
		ServerPlayer thief = player(helper, "vt-thief", table.above(), 4);
		{
			helper.assertTrue(!TrialWorld.use(honest, hall.level(), bowl) || p(honest).stage == 4, "An empty hand put something in the bowl");
			helper.assertTrue(TrialWorld.use(honest, hall.level(), table) && p(honest).flag && carries(honest), "The purse was not given");
			TrialWorld.use(honest, hall.level(), bowl);
			helper.assertTrue(p(honest).stage == 5 && !carries(honest), "The bowl did not take the purse");
			TrialWorld.use(thief, hall.level(), table);
			thief.teleportTo(hall.level(), table.getX() + 300.5, table.getY(), table.getZ() + 0.5, Set.of(), 0, 0, true);
			TrialWorld.step(thief);
			helper.assertTrue(p(thief).stage == 4 && !p(thief).flag && !carries(thief) && p(thief).retryAt > 0, "Leaving the hall with the purse did not turn it to ash");
			done(helper, hall, honest, thief);
		}
	}

	private static void givingTakesLevelsOnlyWhenTheyAreEnough(GameTestHelper helper) {
		Hall hall = hall(helper);
		BlockPos well = hall.zone(Zones.WELL);
		ServerPlayer poor = player(helper, "vt-poor", well.above(), 5);
		ServerPlayer rich = player(helper, "vt-rich", well.above(), 5);
		State state = Mjolnir.state();
		state.worthy.clear();
		{
			poor.experienceLevel = 9;
			TrialWorld.use(poor, hall.level(), well);
			helper.assertTrue(p(poor).stage == 5 && poor.experienceLevel == 9 && !Mjolnir.worthy(poor), "A poor try took levels or made them worthy");
			rich.experienceLevel = 12;
			TrialWorld.use(rich, hall.level(), well);
			helper.assertTrue(p(rich).stage == 6 && rich.experienceLevel == 2, "Ten levels were not taken for the last trial");
			helper.assertTrue(state.isWorthy(rich.getStringUUID()), "The last trial did not make them worthy");
			state.worthy.clear();
			done(helper, hall, poor, rich);
		}
	}

	private static void theChainRunsInOrderAndALaterEventDoesNothing(GameTestHelper helper) {
		Hall hall = hall(helper);
		pool(hall);
		BlockPos well = hall.zone(Zones.WELL);
		State state = Mjolnir.state();
		state.worthy.clear();
		ServerPlayer walker = player(helper, "vt-walker", hall.zone(Zones.RAVEN), 0);
		{
			walker.experienceLevel = 30;
			TrialWorld.use(walker, hall.level(), well);
			TrialWorld.use(walker, hall.level(), hall.zone(Zones.TABLE));
			helper.assertTrue(p(walker).stage == 0 && walker.experienceLevel == 30 && !carries(walker), "A later trial answered before its turn");
			dive(hall, walker, 24);
			helper.assertTrue(p(walker).stage == 1, "Courage");
			walker.teleportTo(hall.level(), hall.zone(Zones.WOLF).getX() + 2.5, hall.zone(Zones.WOLF).getY(), hall.zone(Zones.WOLF).getZ() + 0.5, Set.of(), 0, 0, true);
			TrialWorld.feed(walker, new ItemStack(Items.COOKED_PORKCHOP));
			steps(walker, 25);
			helper.assertTrue(p(walker).stage == 2, "Mercy");
			walker.teleportTo(hall.level(), hall.zone(Zones.RAVEN).getX() + 2.5, hall.zone(Zones.RAVEN).getY(), hall.zone(Zones.RAVEN).getZ() + 0.5, Set.of(), 0, 0, true);
			steps(walker, 25);
			helper.assertTrue(p(walker).stage == 3, "Patience");
			walker.teleportTo(hall.level(), hall.zone(Zones.PAIR).getX() + 0.5, hall.zone(Zones.PAIR).getY(), hall.zone(Zones.PAIR).getZ() + 0.5, Set.of(), 0, 0, true);
			TrialWorld.blocking = pl -> true;
			steps(walker, 25);
			helper.assertTrue(p(walker).stage == 4, "Strength");
			TrialWorld.use(walker, hall.level(), hall.zone(Zones.TABLE));
			TrialWorld.use(walker, hall.level(), hall.zone(Zones.BOWL));
			helper.assertTrue(p(walker).stage == 5, "Honesty");
			TrialWorld.use(walker, hall.level(), well);
			helper.assertTrue(p(walker).stage == 6 && Mjolnir.worthy(walker), "Giving");
			state.worthy.clear();
			done(helper, hall, walker);
		}
	}

	private static void theHammerLiesOnTheHallsPodiumAndOnlyTheWorthyLiftIt(GameTestHelper helper) {
		Hall hall = hall(helper);
		State state = Mjolnir.state();
		state.worthy.clear();
		state.backToPodium(UUID.randomUUID().toString(), System.currentTimeMillis());
		state.podiumDimension = "";
		BlockPos podium = hall.zone(Zones.PODIUM);
		hall.level().getChunk(podium);
		ServerPlayer worthy = player(helper, "vt-lift-a", podium.above(), 6);
		ServerPlayer other = player(helper, "vt-lift-b", podium.above(), 5);
		{
			Podiums.ensure(hall.level());
			helper.assertTrue(state.podiumDimension.equals(hall.level().dimension().identifier().toString()) && state.podiumX == podium.getX() && state.podiumY == podium.getY(),
				"The podium was not put on the hall's spot");
			BlockPos was = new BlockPos(state.podiumX, state.podiumY, state.podiumZ);
			Podiums.ensure(hall.level());
			helper.assertTrue(was.equals(new BlockPos(state.podiumX, state.podiumY, state.podiumZ)) && state.where == Where.PODIUM, "A second call moved it");
			state.setWorthy(worthy.getStringUUID(), true);
			BlockHitResult hit = new BlockHitResult(Vec3.atCenterOf(podium), Direction.UP, podium, false);
			UseBlockCallback.EVENT.invoker().interact(other, hall.level(), InteractionHand.MAIN_HAND, hit);
			helper.assertTrue(state.where == Where.PODIUM && !holds(other, state.id), "An unworthy hand lifted the hammer");
			UseBlockCallback.EVENT.invoker().interact(worthy, hall.level(), InteractionHand.MAIN_HAND, hit);
			helper.assertTrue(state.where == Where.HELD && holds(worthy, state.id), "A worthy hand could not lift the hammer");
			state.worthy.clear();
			// The copy is thrown away and made again: the record names a world that is gone. The stand comes back and the hammer is not made twice.
			String id = state.id;
			state.podiumDimension = "civilcraft:gone_" + UUID.randomUUID().toString().substring(0, 8);
			Podiums.ensure(hall.level());
			helper.assertTrue(state.podiumDimension.equals(hall.level().dimension().identifier().toString()) && id.equals(state.id), "A remade copy did not get its podium back");
			hall.level().setBlock(podium, Blocks.AIR.defaultBlockState(), 3);
			state.podiumDimension = "";
			done(helper, hall, worthy, other);
		}
	}

	private static boolean carries(ServerPlayer player) {
		for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
			if (Clues.isPurse(player.getInventory().getItem(i))) {
				return true;
			}
		}
		return false;
	}

	private static boolean holds(ServerPlayer player, String id) {
		for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
			if (Hammer.holds(player.getInventory().getItem(i), id)) {
				return true;
			}
		}
		return false;
	}
}
