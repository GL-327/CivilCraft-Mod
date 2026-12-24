package com.civilcraft.items.ability.finds;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.catalogue.Cat;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** The Last Step: three more steps of a stair that ended in the air. They come under the foot one at a time and count again after landing. */
final class AirSteps extends Act {
	static final int STEPS = 3;
	private static final double UP = 0.68;
	private static final double ON = 0.42;
	/** Whoever has just jumped may still count as standing for a tick or two. */
	private static final int GRACE = 3;

	private int taken;
	private int since;

	private AirSteps(ServerPlayer owner) {
		super(owner);
	}

	static boolean step(AbilityUse use) {
		ServerPlayer player = use.player();
		if (rests(player) || player.isFallFlying() || player.getAbilities().flying) {
			return City.refuse(player, "There is ground under you. Jump first.");
		}
		AirSteps stair = Act.of(player, AirSteps.class);
		if (stair == null) {
			stair = new AirSteps(player);
			stair.begin();
		}
		if (stair.taken >= STEPS) {
			return City.refuse(player, "That was the last step. Land first.");
		}
		stair.up();
		return true;
	}

	static int taken(ServerPlayer player) {
		AirSteps stair = Act.of(player, AirSteps.class);
		return stair == null ? 0 : stair.taken;
	}

	private static boolean rests(ServerPlayer player) {
		return player.onGround() || player.isInWater() || player.isPassenger() || player.onClimbable();
	}

	private void up() {
		taken++;
		since = 0;
		Vec3 way = Vec3.directionFromRotation(0, owner.getYRot());
		stair(owner.position(), Direction.fromYRot(owner.getYRot()));
		Cat.launch(owner, new Vec3(way.x * ON, UP, way.z * ON));
		owner.resetFallDistance();
		Sfx.play(level, owner.position(), City.sound("block.stone.place"), 1f, 0.8f + taken * 0.15f);
		int left = STEPS - taken;
		City.tell(owner, left == 0 ? "&7That was the last step." : "&f" + left + (left == 1 ? " step left" : " steps left"));
	}

	/** One stair of stone comes together under the foot, holds for a moment and falls. */
	private void stair(Vec3 feet, Direction way) {
		BlockState stone = Blocks.STONE_BRICK_STAIRS.defaultBlockState().setValue(StairBlock.FACING, way);
		Scene scene = Scene.at(level, feet.add(0, -0.55, 0)).budget(SceneVfx.Kind.COSMETIC, 1);
		BlockDisplayElement block = scene.add(Displays.block(stone, Xf.identity().scale(0.3f).centered()));
		scene.at(1, () -> scene.tween(block, Xf.identity().scale(1.05f).centered(), 2));
		scene.at(8, () -> scene.tween(block, Xf.at(0, -1.6, 0).rotX(35).scale(0.05f).centered(), 9));
		scene.lifetime(18).start();
		level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, stone), feet.x, feet.y - 0.1, feet.z, 8, 0.35, 0.05, 0.35, 0.05);
	}

	@Override
	protected boolean step(int age) {
		return since++ < GRACE || !rests(owner);
	}

	@Override
	protected void end(boolean cut) {
	}
}
