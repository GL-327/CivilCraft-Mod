package com.civilcraft.world.copies.valhalla;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * What the hall shows of the trials: the clues, the raven, the purse, the six runes, the wolf in its snare and the two fighters.
 * Each is made when a player comes near and taken away when none is. Everything is the same for everybody, so a trial that one
 * player finishes breaks nobody else's. Only the runes look at who is standing by them.
 */
final class Clues {
	static final String WOLF_TAG = "valhalla_wolf", FIGHTER_TAG = "valhalla_fighter", RAVEN_TAG = "valhalla_hall_raven";
	static final String PURSE = "Purse of the Bench";
	private static final int NEAR = 56;
	private static final int WOLF_BACK = 6000;
	private static final String[] RUNE = {"\u16A0", "\u16A2", "\u16A6", "\u16A8", "\u16B1", "\u16B2"};

	private static final class Live {
		Scene scene;
		TextDisplayElement rune;
		int shown = -1;
	}

	private static final Map<String, Live> LIVE = new HashMap<>();
	private static long wolfGone = -WOLF_BACK;
	private static int beat;
	private static boolean ready;

	private Clues() {
	}

	static void init() {
		if (ready) {
			return;
		}
		ready = true;
		Tasks.every(10, Clues::sync);
		Tasks.every(4, Clues::turnRaven);
	}

	static void noteWolfDied(long now) {
		wolfGone = now;
	}

	private static String key(ServerLevel level, String name) {
		return level.dimension().identifier() + "/" + name;
	}

	static void sync() {
		beat++;
		for (ServerLevel level : Tasks.server().getAllLevels()) {
			if (!TrialWorld.isHall(level)) {
				continue;
			}
			List<ServerPlayer> players = level.players();
			if (Zones.hall() == null) {
				continue;
			}
			text(level, players, "edge", Zones.LEAP_EDGE, "The floor you want\nis the one you cannot see.");
			text(level, players, "gate", Zones.WOLF, "Scratches in the post.\nIt bit the last hand that reached.\nIt has not bitten the one that fed it.", 1.6);
			text(level, players, "perch", Zones.RAVEN, "It watches all who come.\nBe as still as it is.", 2.4);
			text(level, players, "yard", Zones.PAIR, "Two at it since before you came.\nStand where they pass. Take no side.", 2.6);
			text(level, players, "bench", Zones.TABLE, "Somebody's. Nobody is looking.", 1.9);
			text(level, players, "bowl", Zones.BOWL, "For what is not yours.", 1.4);
			text(level, players, "well", Zones.WELL, "The rope is cut. It still drinks.", 1.8);
			item(level, players, "purse", Zones.TABLE, purse(), 1.1, 0.7f);
			for (int i = 1; i <= Zones.RUNES; i++) {
				rune(level, players, i);
			}
			wolf(level, players);
			raven(level, players);
			fighters(level, players);
		}
	}

	static ItemStack purse() {
		ItemStack stack = new ItemStack(Items.GOLD_NUGGET);
		stack.set(net.minecraft.core.component.DataComponents.CUSTOM_NAME, net.minecraft.network.chat.Component.literal(PURSE));
		return stack;
	}

	static boolean isPurse(ItemStack stack) {
		return stack.is(Items.GOLD_NUGGET) && stack.getHoverName().getString().equals(PURSE);
	}

	private static boolean near(List<ServerPlayer> players, BlockPos at, double range) {
		for (ServerPlayer player : players) {
			if (player.distanceToSqr(at.getX() + 0.5, at.getY(), at.getZ() + 0.5) <= range * range) {
				return true;
			}
		}
		return false;
	}

	/** Makes the scene when somebody is near and ends it when nobody is. Returns it when it stands. */
	private static Live ensure(ServerLevel level, List<ServerPlayer> players, String name, String zone) {
		BlockPos at = Zones.at(zone);
		String key = key(level, name);
		Live live = LIVE.get(key);
		boolean want = at != null && near(players, at, NEAR);
		if (live != null && (!want || live.scene.isEnded())) {
			live.scene.stop();
			LIVE.remove(key);
			live = null;
		}
		if (!want || live != null) {
			return live;
		}
		live = new Live();
		live.scene = Scene.at(level, Vec3.atBottomCenterOf(at));
		LIVE.put(key, live);
		return live;
	}

	private static void text(ServerLevel level, List<ServerPlayer> players, String name, String zone, String words) {
		text(level, players, name, zone, words, 1.5);
	}

	private static void text(ServerLevel level, List<ServerPlayer> players, String name, String zone, String words, double height) {
		boolean had = LIVE.containsKey(key(level, name));
		Live live = ensure(level, players, name, zone);
		if (live == null || had) {
			return;
		}
		TextDisplayElement e = Displays.text(Txt.of("&7" + words), Xf.at(0, height, 0).scale(0.55f));
		Displays.billboard(e, Display.BillboardConstraints.CENTER);
		live.scene.add(e);
		live.scene.start();
	}

	private static void item(ServerLevel level, List<ServerPlayer> players, String name, String zone, ItemStack stack, double height, float size) {
		boolean had = LIVE.containsKey(key(level, name));
		Live live = ensure(level, players, name, zone);
		if (live == null || had) {
			return;
		}
		var e = Displays.item(stack, Xf.at(0, height, 0).scale(size));
		Displays.billboard(e, Display.BillboardConstraints.CENTER);
		live.scene.add(e);
		live.scene.start();
	}

	private static void rune(ServerLevel level, List<ServerPlayer> players, int stage) {
		String name = Zones.rune(stage);
		boolean had = LIVE.containsKey(key(level, name));
		Live live = ensure(level, players, name, name);
		if (live == null) {
			return;
		}
		if (!had) {
			live.rune = Displays.text(Txt.of("&8" + RUNE[stage - 1]), Xf.at(0, 1.2, 0).scale(2.2f));
			Displays.billboard(live.rune, Display.BillboardConstraints.CENTER);
			Displays.fullBright(live.rune);
			live.scene.add(live.rune);
			live.scene.start();
		}
		BlockPos at = Zones.at(name);
		ServerPlayer nearest = null;
		double best = 30 * 30;
		for (ServerPlayer player : players) {
			double d = player.distanceToSqr(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
			if (d < best) {
				best = d;
				nearest = player;
			}
		}
		if (nearest == null) {
			return;
		}
		int warm = TrialWorld.progress(nearest).stage >= stage ? 1 : 0;
		if (warm != live.shown) {
			live.shown = warm;
			live.rune.setText(Txt.of((warm == 1 ? "&6&l" : "&8") + RUNE[stage - 1]));
			live.scene.touch();
		}
	}

	private static void wolf(ServerLevel level, List<ServerPlayer> players) {
		BlockPos at = Zones.at(Zones.WOLF);
		if (at == null) {
			return;
		}
		AABB box = new AABB(at).inflate(5);
		List<Mob> found = level.getEntitiesOfClass(Mob.class, box, m -> m.entityTags().contains(WOLF_TAG));
		if (!near(players, at, NEAR)) {
			found.forEach(Mob::discard);
			return;
		}
		for (int i = 1; i < found.size(); i++) {
			found.get(i).discard();
		}
		if (found.isEmpty() && level.getGameTime() - wolfGone >= WOLF_BACK) {
			Mob wolf = spawn(level, "valhalla_snared_wolf", EntityTypes.WOLF, Vec3.atBottomCenterOf(at));
			if (wolf != null) {
				wolf.addTag(WOLF_TAG);
			}
		}
	}

	static boolean wolfAlive(ServerLevel level) {
		BlockPos at = Zones.at(Zones.WOLF);
		return at != null && !level.getEntitiesOfClass(Mob.class, new AABB(at).inflate(5), m -> m.entityTags().contains(WOLF_TAG) && m.isAlive()).isEmpty();
	}

	private static void fighters(ServerLevel level, List<ServerPlayer> players) {
		BlockPos at = Zones.at(Zones.PAIR);
		if (at == null) {
			return;
		}
		AABB box = new AABB(at).inflate(6);
		List<Mob> found = new ArrayList<>(level.getEntitiesOfClass(Mob.class, box, m -> m.entityTags().contains(FIGHTER_TAG)));
		if (!near(players, at, NEAR)) {
			found.forEach(Mob::discard);
			return;
		}
		while (found.size() > 2) {
			found.remove(found.size() - 1).discard();
		}
		while (found.size() < 2) {
			// The two from the copy's own land: a fallen fighter and a shield brother, dressed as they are out in its fields.
			double side = found.isEmpty() || found.getFirst().getX() > at.getX() + 0.5 ? -1.6 : 1.6;
			Mob fighter = spawn(level, side < 0 ? "valhalla_fallen" : "valhalla_brother", EntityTypes.VINDICATOR,
				new Vec3(at.getX() + 0.5 + side, at.getY(), at.getZ() + 0.5));
			if (fighter == null) {
				return;
			}
			fighter.setSilent(true);
			fighter.addTag(FIGHTER_TAG);
			fighter.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_AXE));
			fighter.setYRot(side < 0 ? -90 : 90);
			fighter.setYBodyRot(fighter.getYRot());
			fighter.setYHeadRot(fighter.getYRot());
			found.add(fighter);
		}
		found.sort(java.util.Comparator.comparingDouble(Mob::getX));
		round(found, at);
	}

	/**
	 * One round of the loop each half second: they trade blows, one flinches and goes down on a knee and gets up again, and the next
	 * round has the other one lose and a blow more or less. {@code beat} counts the half seconds.
	 */
	private static void round(List<Mob> pair, BlockPos at) {
		int round = beat / 8, phase = beat % 8, loser = (round * 5 + round / 3) % 2;
		Mob down = pair.get(loser), up = pair.get(1 - loser);
		double home = at.getX() + 0.5 + (loser == 0 ? -1.6 : 1.6);
		if (phase < 4 + round % 2) {
			pair.get((phase + round) % 2).swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT);
			down.setShiftKeyDown(false);
			down.setPos(home, down.getY(), down.getZ());
		} else if (phase == 5) {
			up.swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT);
			down.level().broadcastEntityEvent(down, (byte) 2);
			down.setPos(home + (loser == 0 ? -0.6 : 0.6), down.getY(), down.getZ());
		} else if (phase == 6) {
			down.setShiftKeyDown(true);
		} else if (phase == 7) {
			down.setShiftKeyDown(false);
			down.setPos(home, down.getY(), down.getZ());
		}
	}

	/**
	 * A creature of the copy's own, if it has been registered, or the plain animal when it has not (a test world). It stands where it
	 * is put and does nothing but what the clues make it do.
	 */
	private static Mob spawn(ServerLevel level, String id, EntityType<? extends Mob> plain, Vec3 at) {
		MobType type = MobType.byId(id);
		Mob mob;
		if (type != null) {
			mob = Mobs.spawn(type, level, at);
		} else {
			mob = plain.create(level, EntitySpawnReason.COMMAND);
			if (mob == null) {
				return null;
			}
			mob.setPos(at);
			level.addFreshEntity(mob);
		}
		mob.setNoAi(true);
		mob.setPersistenceRequired();
		return mob;
	}

	/** The raven on its post: one, made when somebody is near, and put away when nobody is. It cannot be hurt. */
	private static void raven(ServerLevel level, List<ServerPlayer> players) {
		BlockPos at = Zones.at(Zones.RAVEN);
		if (at == null) {
			return;
		}
		List<Mob> found = level.getEntitiesOfClass(Mob.class, new AABB(at).inflate(5), m -> m.entityTags().contains(RAVEN_TAG));
		if (!near(players, at, NEAR)) {
			found.forEach(Mob::discard);
			return;
		}
		for (int i = 1; i < found.size(); i++) {
			found.get(i).discard();
		}
		if (found.isEmpty()) {
			Mob raven = spawn(level, "valhalla_raven", EntityTypes.PARROT, Vec3.atBottomCenterOf(at));
			if (raven != null) {
				raven.addTag(RAVEN_TAG);
				raven.setPermanentlyInvulnerable(true);
				raven.setSilent(true);
			}
		}
	}

	/** Turns each raven to whoever is nearest, a few times a second. It is always looking at you. */
	static void turnRaven() {
		for (ServerLevel level : Tasks.server().getAllLevels()) {
			BlockPos at = Zones.at(Zones.RAVEN);
			if (at == null || !TrialWorld.isHall(level)) {
				continue;
			}
			for (Mob raven : level.getEntitiesOfClass(Mob.class, new AABB(at).inflate(5), m -> m.entityTags().contains(RAVEN_TAG))) {
				ServerPlayer nearest = null;
				double best = 40 * 40;
				for (ServerPlayer player : level.players()) {
					double d = player.distanceToSqr(raven);
					if (d < best) {
						best = d;
						nearest = player;
					}
				}
				if (nearest != null) {
					float yaw = (float) (Mth.atan2(nearest.getZ() - raven.getZ(), nearest.getX() - raven.getX()) * 57.29577951308232) - 90.0F;
					raven.setYRot(yaw);
					raven.setYBodyRot(yaw);
					raven.setYHeadRot(yaw);
				}
			}
		}
	}
}
