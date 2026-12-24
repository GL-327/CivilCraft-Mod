package com.civilcraft.items.ability.mjolnir;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Pack;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.State;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Where;
import com.civilcraft.vfx.FloatingItem;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.WorldProps;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The stand Mjolnir lies on. {@link #place} puts it anywhere, which is all the Valhalla copy has to do. The hammer is shown to
 * everybody while it is there and only a worthy player can lift it. When it is somewhere else the stand shows nothing.
 */
public final class Podium {
	private static final String PROP = "mjolnir";
	private static boolean ready;

	private Podium() {
	}

	/** Puts the podium at {@code pos}: a block of dark stone with the hammer over it. Moves the old one if there was one. */
	public static void place(ServerLevel level, BlockPos pos) {
		State state = Mjolnir.state();
		ServerLevel old = state.podiumDimension.isBlank() ? null : Mjolnir.level(state.podiumDimension);
		if (old != null) {
			WorldProps.remove(old, new BlockPos(state.podiumX, state.podiumY, state.podiumZ), PROP);
		}
		state.podiumDimension = level.dimension().identifier().toString();
		state.podiumX = pos.getX();
		state.podiumY = pos.getY();
		state.podiumZ = pos.getZ();
		Mjolnir.changed();
		level.setBlockAndUpdate(pos, Blocks.POLISHED_BLACKSTONE.defaultBlockState());
		listen();
		sync();
	}

	/** Called when the server starts: the podium's chunks rebuild its display themselves when they load. */
	static void restore() {
		listen();
		sync();
	}

	static @Nullable ServerLevel level() {
		State state = Mjolnir.state();
		return state.podiumDimension.isBlank() ? null : Mjolnir.level(state.podiumDimension);
	}

	static BlockPos pos() {
		State state = Mjolnir.state();
		return new BlockPos(state.podiumX, state.podiumY, state.podiumZ);
	}

	/** Shows the hammer over the podium while it is there and nothing otherwise. */
	static void sync() {
		ServerLevel level = level();
		if (level == null) {
			return;
		}
		BlockPos pos = pos();
		boolean shown = WorldProps.get(level, pos, PROP) != null;
		if (Mjolnir.state().where == Where.PODIUM) {
			if (!shown) {
				WorldProps.put(level, pos, PROP, () -> FloatingItem.levitate(level, Vec3.atBottomCenterOf(pos).add(0, 0.9, 0), Pack.solid(CustomItems.stack(Hammer.ID, 1)),
					new FloatingItem.Options(0.45, 0.06, 1.5f, 400, 10)).scene());
			}
		} else if (shown) {
			WorldProps.remove(level, pos, PROP);
		}
	}

	private static void listen() {
		if (ready) {
			return;
		}
		ready = true;
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (!(player instanceof ServerPlayer sp) || hand != InteractionHand.MAIN_HAND || !(level instanceof ServerLevel server) || !isPodium(server, hit.getBlockPos())) {
				return InteractionResult.PASS;
			}
			lift(sp, server);
			return InteractionResult.SUCCESS_SERVER;
		});
	}

	private static boolean isPodium(ServerLevel level, BlockPos at) {
		State state = Mjolnir.state();
		return !state.podiumDimension.isBlank() && level.dimension().identifier().toString().equals(state.podiumDimension) && at.equals(pos());
	}

	/** A player's hand on the podium. Only a worthy one takes the hammer. */
	static void lift(ServerPlayer player, ServerLevel level) {
		State state = Mjolnir.state();
		if (state.where != Where.PODIUM) {
			Txt.send(player, "&7Nothing lies here now.");
			return;
		}
		if (!Mjolnir.worthy(player)) {
			Powers.refuse(player);
			return;
		}
		ItemStack hammer = Hammer.unique(state.id);
		if (!player.getInventory().add(hammer)) {
			Txt.send(player, "&7Make room in your pack first.");
			return;
		}
		state.heldBy(player.getStringUUID(), player.getPlainTextName(), System.currentTimeMillis());
		Mjolnir.changed();
		sync();
		Vec3 at = Vec3.atBottomCenterOf(pos()).add(0, 1, 0);
		Sfx.play(level, at, SoundEvents.LIGHTNING_BOLT_THUNDER, 1.4f, 0.7f);
		Powers.lightning(level, at, player);
		Txt.send(player, "&7It rises for you.");
	}
}
