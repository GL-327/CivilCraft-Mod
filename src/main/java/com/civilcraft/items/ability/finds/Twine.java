package com.civilcraft.items.ability.finds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Surveyor's Twine: a box between two blocks, strung with twine that only its owner sees, with its sides and what is in it written on it. */
final class Twine extends Act {
	static final int STAYS = 1200;
	static final int LONGEST = 256;
	private static final double REACH = 48;
	private static final float THICK = 0.06f;
	private static final int YELLOW = 0xFFD24A;

	private final BlockPos first;
	private @Nullable BlockPos second;
	private @Nullable OnlyFor lines;
	private @Nullable TextDisplayElement words;
	private int since;

	private Twine(ServerPlayer owner, BlockPos first) {
		super(owner);
		this.first = first;
		string(first, first);
	}

	static boolean peg(AbilityUse use) {
		ServerPlayer player = use.player();
		BlockHitResult hit = Finds.aimed(player, REACH);
		if (hit == null) {
			return City.refuse(player, "There is no block there to peg it to.");
		}
		BlockPos pos = hit.getBlockPos();
		Twine open = Act.of(player, Twine.class);
		if (open == null || open.second != null) {
			if (open != null) {
				open.finish(false);
			}
			new Twine(player, pos).begin();
			City.tell(player, "&fPegged. &7Now the other corner.");
			Sfx.playTo(player, SoundEvents.LEAD_TIED, 0.9f, 1.3f);
			return true;
		}
		Box box = Box.of(open.first, pos);
		if (box.longest() > LONGEST) {
			return City.refuse(player, "The twine is " + LONGEST + " blocks long. That is " + box.longest() + ".");
		}
		open.second = pos;
		open.since = 0;
		open.string(open.first, pos);
		City.tell(player, "&f" + box.x + " x " + box.y + " x " + box.z + " &7and &f" + Txt.num(box.blocks()) + " &7blocks");
		Sfx.playTo(player, SoundEvents.LEAD_TIED, 0.9f, 0.9f);
		return true;
	}

	/** The sides of the box that has these two blocks in its corners. Both belong to it. */
	record Box(int x, int y, int z) {
		static Box of(BlockPos a, BlockPos b) {
			return new Box(Math.abs(a.getX() - b.getX()) + 1, Math.abs(a.getY() - b.getY()) + 1, Math.abs(a.getZ() - b.getZ()) + 1);
		}

		long blocks() {
			return (long) x * y * z;
		}

		int longest() {
			return Math.max(x, Math.max(y, z));
		}
	}

	private void string(BlockPos a, BlockPos b) {
		if (lines != null) {
			lines.close();
		}
		Vec3 low = low(a, b);
		Box box = Box.of(a, b);
		lines = new OnlyFor(owner, low);
		for (int i = 0; i < 4; i++) {
			int u = i & 1, v = i >> 1;
			edge(0, u * box.y, v * box.z, box.x, 0, 0);
			edge(u * box.x, 0, v * box.z, 0, box.y, 0);
			edge(u * box.x, v * box.y, 0, 0, 0, box.z);
		}
		words = null;
		if (second != null) {
			words = Displays.billboard(Displays.fullBright(Displays.text(text(box), sized(low, box))), Display.BillboardConstraints.CENTER);
			words.setBackground(0x70000000);
			words.setSeeThrough(true);
			lines.add(Displays.viewRange(words, 6));
		}
		lines.show();
	}

	private static Vec3 low(BlockPos a, BlockPos b) {
		return new Vec3(Math.min(a.getX(), b.getX()), Math.min(a.getY(), b.getY()), Math.min(a.getZ(), b.getZ()));
	}

	/** One side of the box, a hair outside it, so that it does not flicker in the blocks it runs along. */
	private void edge(double x, double y, double z, float dx, float dy, float dz) {
		Xf along = Xf.at(x - THICK / 2, y - THICK / 2, z - THICK / 2).scale(Math.max(THICK, dx + THICK), Math.max(THICK, dy + THICK), Math.max(THICK, dz + THICK));
		lines.add(Displays.viewRange(Displays.fullBright(Displays.block(Blocks.WOOL.pick(net.minecraft.world.item.DyeColor.YELLOW).defaultBlockState(), along)), 6));
	}

	private static Component text(Box box) {
		return Txt.of("&f" + box.x + " &7x &f" + box.y + " &7x &f" + box.z + "\n&e" + Txt.num(box.blocks()) + " &7blocks");
	}

	private Xf sized(Vec3 low, Box box) {
		Vec3 middle = new Vec3(box.x / 2.0, box.y / 2.0, box.z / 2.0);
		float size = (float) Math.clamp(low.add(middle).distanceTo(owner.getEyePosition()) / 9, 0.8, 8);
		return Xf.at(middle).scale(size);
	}

	@Override
	protected boolean step(int age) {
		if (lines != null) {
			BlockPos to = second == null ? first : second;
			if (words != null && since % 10 == 0) {
				Displays.tween(words, sized(low(first, to), Box.of(first, to)), 10);
			}
			if (since % 10 == 0 && Viewers.bedrock(owner)) {
				dots(low(first, to), Box.of(first, to));
			}
			lines.tick();
		}
		return since++ < STAYS;
	}

	/** The corners and the sides in dots, for those who see no displays. */
	private void dots(Vec3 low, Box box) {
		ParticleOptions dust = Viewers.dust(YELLOW, 1.6f);
		for (int i = 0; i < 4; i++) {
			int u = i & 1, v = i >> 1;
			row(dust, low.add(0, u * box.y, v * box.z), new Vec3(box.x, 0, 0));
			row(dust, low.add(u * box.x, 0, v * box.z), new Vec3(0, box.y, 0));
			row(dust, low.add(u * box.x, v * box.y, 0), new Vec3(0, 0, box.z));
		}
	}

	private void row(ParticleOptions dust, Vec3 from, Vec3 side) {
		int steps = (int) Math.min(24, Math.ceil(side.length()));
		for (int i = 0; i <= steps; i++) {
			Vec3 at = from.add(side.scale(i / (double) steps));
			level.sendParticles(owner, dust, true, true, at.x, at.y, at.z, 1, 0, 0, 0, 0);
		}
	}

	@Override
	protected void end(boolean cut) {
		if (lines != null) {
			lines.close();
			lines = null;
		}
	}
}
