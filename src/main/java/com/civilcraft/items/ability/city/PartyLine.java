package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Party Line: a pillar of light where its owner looks that only their own people see, and a ring for everybody on the line. */
final class PartyLine extends Act {
	private static final int SHINES = 400;
	private static final int FADES = 8;
	private static final double FAR = 64;
	private static final int DOWN = 96;
	/** Two of a party who both put up a light can tell them apart most of the time. */
	private static final int[] COLOURS = {0xFF5A4A, 0xFFC84A, 0x6BE36B, 0x59C8FF, 0xC48BFF, 0xFF8AC4};

	private final Vec3 at;
	private final int rgb;
	private final Map<UUID, SignalLight> lights = new HashMap<>();
	private final Set<UUID> told = new HashSet<>();

	private PartyLine(ServerPlayer owner, Vec3 at) {
		super(owner);
		this.at = at;
		rgb = COLOURS[Math.floorMod(owner.getUUID().hashCode(), COLOURS.length)];
	}

	static boolean ring(AbilityUse use) {
		ServerPlayer player = use.player();
		Vec3 at = look(player);
		if (at == null) {
			return City.refuse(player, "There is nothing there to put a light on.");
		}
		PartyLine old = Act.of(player, PartyLine.class);
		if (old != null) {
			old.finish(false);
		}
		new PartyLine(player, at).begin();
		Fx.burst(use.level(), player.getEyePosition(), 1.2, 0xFFE0A0, 4, 14, "note_quaver");
		return true;
	}

	/** At the feet of the enemy they look at, in front of a wall or on the ground under whatever else they look at. */
	private static @Nullable Vec3 look(ServerPlayer player) {
		LivingEntity enemy = Gear.aimedEnemy(player, FAR);
		if (enemy != null && player.hasLineOfSight(enemy)) {
			return enemy.position();
		}
		Vec3 eye = player.getEyePosition(), to = eye.add(player.getLookAngle().scale(FAR));
		BlockHitResult hit = player.level().clip(new ClipContext(eye, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, player));
		boolean free = hit.getType() == HitResult.Type.MISS;
		if (!free && hit.getDirection() == Direction.UP) {
			return hit.getLocation();
		}
		Vec3 point = free ? to : hit.getLocation().add(hit.getDirection().getUnitVec3().scale(0.5));
		double ground = Terrain.surface(player.level(), point.x, point.z, point.y + 0.01, 0, DOWN, new BlockPos.MutableBlockPos());
		return !Double.isNaN(ground) ? new Vec3(point.x, ground, point.z) : free ? null : point;
	}

	@Override
	protected boolean step(int age) {
		if (age % 10 == 0) {
			call();
		}
		if (age == 0) {
			int others = told.size();
			City.tell(owner, others == 0 ? "&fThe light is up. &7Nobody else is on the line." : "&fThe light is up. &e" + others + (others == 1 ? " &fsees it." : " &fsee it."));
		}
		if (age < 32 && (age % 16 == 0 || age % 16 == 2 || age % 16 == 4 || age % 16 == 6)) {
			lights.values().forEach(light -> Sfx.playTo(light.viewer, SoundEvents.NOTE_BLOCK_BELL.value(), 0.55f, age % 4 == 0 ? 1.5f : 1.8f));
		}
		if (age == SHINES - FADES) {
			lights.values().forEach(light -> light.fade(FADES));
		} else if (age < SHINES - FADES) {
			lights.values().forEach(SignalLight::shine);
		}
		return age < SHINES;
	}

	/** Everybody who is on the line and in this world sees it, from now on or no longer. The others are told once. */
	private void call() {
		Set<UUID> here = new HashSet<>();
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			if (!Allies.of(owner, player)) {
				continue;
			}
			boolean sees = player.level() == level && !player.hasDisconnected();
			if (sees) {
				here.add(player.getUUID());
				SignalLight light = lights.get(player.getUUID());
				// Whoever died and came back is somebody new to the game.
				if (light == null || light.viewer != player) {
					if (light != null) {
						light.close();
					}
					lights.put(player.getUUID(), new SignalLight(player, level, at, owner.getPlainTextName(), rgb));
				}
			}
			if (player != owner && told.add(player.getUUID())) {
				City.tell(player, "&e" + owner.getPlainTextName() + (sees ? " &fput up a light for you." : " &fput up a light in another world."));
				if (!sees) {
					Sfx.playTo(player, SoundEvents.NOTE_BLOCK_BELL.value(), 0.5f, 1.5f);
				}
			}
		}
		lights.entrySet().removeIf(entry -> {
			if (here.contains(entry.getKey())) {
				return false;
			}
			entry.getValue().close();
			return true;
		});
	}

	@Override
	protected void left(ServerPlayer player) {
		SignalLight light = lights.remove(player.getUUID());
		if (light != null) {
			light.close();
		}
	}

	@Override
	protected void end(boolean cut) {
		lights.values().forEach(SignalLight::close);
		lights.clear();
	}
}
