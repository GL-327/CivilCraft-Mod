package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Overdue Book: it flies out, opens in the air and throws its pages about. When it has had enough it claps shut and comes home. */
final class OverdueBook extends Act {
	/** What the pages do to an enemy each half second. */
	static final double CUT = 90;
	private static final double SCALING = 0.25;
	private static final int BEAT = 10;
	private static final int SLOWED = 30;
	private static final int READS = 80;
	private static final double FAR = 14;
	private static final int OUT = 9;
	private static final int OPENS = 5;
	private static final int SHUTS = 5;
	private static final int BLUE = 0x4A78D8;
	private static final int PAPER = 0xF6EDD2;
	private static final float SIZE = 0.8f;
	private static final float OPEN = 1.8f;
	/** How thick the pages of one half are at size 1. Shut, the halves stand that far apart. */
	private static final double THICK = 0.13;
	/** A new page every so many ticks, and how often each is moved on. */
	private static final int NEXT = 2;
	private static final int STEP = 3;

	private record Page(ItemDisplayElement element, double start, double low, int born, float tumble) {
	}

	private final Vec3 from;
	private final Vec3 place;
	private final float yaw;
	private final Thrown book;
	private final List<Page> pages = new ArrayList<>();
	private Scene scene;
	private ItemDisplayElement[] halves;
	private boolean shut;

	private OverdueBook(AbilityUse use, Vec3 place) {
		super(use.player());
		this.place = place;
		yaw = 180 - owner.getYRot();
		from = owner.getEyePosition().add(owner.getLookAngle().scale(0.6)).add(0, -0.25, 0);
		book = new Thrown(owner, use.stack(), City.BOOK, from, xf -> xf.rotY(yaw).scale(0.3f), BLUE);
	}

	static boolean open(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, OverdueBook.class) != null) {
			return false;
		}
		new OverdueBook(use, aim(player)).begin();
		Sfx.play(use.level(), player.getEyePosition(), SoundEvents.TRIDENT_THROW.value(), 0.6f, 1.2f);
		Sfx.play(use.level(), player.getEyePosition(), SoundEvents.BOOK_PAGE_TURN.value(), 1f, 0.7f);
		return true;
	}

	/** Over the enemy they look at, or in front of what else they look at, and never in a wall. */
	private static Vec3 aim(ServerPlayer player) {
		Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
		LivingEntity enemy = Gear.aimedEnemy(player, FAR);
		Vec3 to = enemy != null ? enemy.position().add(0, enemy.getBbHeight() + 0.7, 0) : eye.add(look.scale(FAR));
		BlockHitResult wall = player.level().clip(new ClipContext(eye, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		if (wall.getType() == HitResult.Type.MISS) {
			return to;
		}
		Vec3 back = wall.getLocation().subtract(to.subtract(eye).normalize().scale(0.7));
		return wall.getDirection() == Direction.UP ? back.add(0, 1.1, 0) : back;
	}

	@Override
	protected boolean step(int age) {
		if (age < OUT) {
			double k = (age + 1) / (double) OUT;
			Vec3 at = from.lerp(place, 1 - Math.pow(1 - k, 1.8)).add(0, Math.sin(k * Math.PI) * 0.7, 0);
			book.to(at, xf -> xf.rotY((float) (yaw + k * 720)).rotX((float) (Math.sin(k * Math.PI) * 60)).scale(SIZE), 1);
			return true;
		}
		int since = age - OUT;
		if (since == 0) {
			unfold();
		}
		if (since <= OPENS + READS) {
			read(since);
			return true;
		}
		if (since <= OPENS + READS + SHUTS) {
			if (since == OPENS + READS + 1) {
				clap();
			}
			return true;
		}
		return !book.comesHome(SIZE);
	}

	/** One half of the open book, {@code up} degrees from flat. */
	private Xf half(int side, double up, double turn, double bob, float size) {
		double way = yaw + turn + side * 180, a = Math.toRadians(way), out = Math.sin(Math.toRadians(up)) * THICK * size;
		return Xf.at(Math.cos(a) * out, bob, -Math.sin(a) * out).rotY((float) way).rotZ((float) up).scale(size);
	}

	private void unfold() {
		scene = Scene.at(level, place).budget(SceneVfx.Kind.ESSENTIAL, 2 + PageSpiral.FLIES / NEXT + 1).javaOnly();
		halves = new ItemDisplayElement[2];
		for (int i = 0; i < 2; i++) {
			halves[i] = scene.add(Displays.viewRange(Parts.lit("book_half", half(i, 88, 0, 0, SIZE)), 1f));
		}
		scene.start();
		book.to(place, xf -> xf.scale(0.01f), 1);
		Sfx.play(level, place, SoundEvents.BOOK_PUT, 1.3f, 0.7f);
		Sfx.play(level, place, SoundEvents.ILLUSIONER_PREPARE_MIRROR, 0.6f, 1.5f);
		Fx.ring(level, place.add(0, -0.4, 0), PageSpiral.REACH, BLUE, OPENS + READS, "ring_dotted");
		Fx.burst(level, place, 1.6, PAPER, 8, 14, "mote");
	}

	private void read(int since) {
		if (since == 1) {
			fold(6, 0, 0.25, OPEN, OPENS - 1);
		}
		if (since >= OPENS && since % 8 == 5) {
			int next = since + 8;
			fold(8 + 7 * Math.sin(next * 0.6), next * 2.4, 0.25 + 0.12 * Math.sin(next * 0.16), OPEN, 8);
		}
		if (since >= OPENS && since < OPENS + READS - PageSpiral.FLIES / 2 && since % NEXT == 0) {
			double start = since * 67;
			Page page = new Page(scene.add(Displays.viewRange(Parts.lit("book_page", Xf.at(0, 0.3, 0).scale(0.02f)), 0.9f)), start, level.getRandom().nextDouble(), since,
				level.getRandom().nextFloat() * 90 - 45);
			pages.add(page);
		}
		for (Page page : List.copyOf(pages)) {
			int flown = since - page.born();
			if (flown > PageSpiral.FLIES) {
				scene.remove(page.element());
				pages.remove(page);
			} else if (flown % STEP == 1) {
				fly(page, flown);
			}
		}
		if (since % 4 == 1) {
			Sfx.play(level, place, SoundEvents.BOOK_PAGE_TURN.value(), 0.8f, 0.8f + level.getRandom().nextFloat() * 0.7f);
			level.sendParticles(ParticleTypes.ENCHANT, place.x, place.y + 0.8, place.z, 10, 1.4, 0.6, 1.4, 0.4);
		}
		if (since >= OPENS && (since - OPENS) % BEAT == 0) {
			cut();
		}
		if (since % 3 == 0) {
			forBedrock(since);
		}
	}

	private void fold(double up, double turn, double bob, float size, int ticks) {
		for (int i = 0; i < 2; i++) {
			scene.tween(halves[i], half(i, up, turn, bob, size), ticks);
		}
	}

	private void fly(Page page, int flown) {
		PageSpiral.Place to = PageSpiral.at(page.start(), page.low(), flown + STEP - 1);
		scene.tween(page.element(), Xf.at(to.x(), to.y(), to.z()).rotY((float) -to.angle()).rotX(page.tumble() + flown * 14).rotZ(page.tumble()).scale((float) Math.max(0.02, to.size() * 0.85)), STEP);
	}

	private void cut() {
		for (LivingEntity enemy : Damage.area(level, place, PageSpiral.REACH, owner, Hit.ability(CUT, SCALING).ignoringIFrames().knockback(0), Gear.enemies(owner))) {
			Gear.slow(enemy, SLOWED, BEAT * 2 + 5);
			Vec3 chest = enemy.position().add(0, enemy.getBbHeight() * 0.6, 0);
			Fx.slash(level, chest, level.getRandom().nextFloat() * 360, level.getRandom().nextFloat() * 120 - 60, 1.1, PAPER, 6, "slash_thin");
			Sfx.play(level, chest, SoundEvents.SHEEP_SHEAR, 0.5f, 1.6f);
		}
	}

	/** For Bedrock the pages are four arms of dust that turn round the book. */
	private void forBedrock(int since) {
		if (Viewers.bedrockNear(level, place).isEmpty()) {
			return;
		}
		for (int arm = 0; arm < 4; arm++) {
			for (int tick = 3; tick <= PageSpiral.FLIES; tick += 4) {
				PageSpiral.Place at = PageSpiral.at(arm * 90 + since * 13, 0.5, tick);
				Viewers.particle(level, place.add(at.x(), at.y(), at.z()), Viewers.dust(PAPER, 1.1f), 1, 0, 0, 0, 0);
			}
		}
		Viewers.ring(level, place, 0.5, Viewers.dust(BLUE, 1.4f), 8);
	}

	/** It claps shut on the last of its pages. */
	private void clap() {
		shut = true;
		pages.forEach(page -> scene.tween(page.element(), Xf.at(0, 0.3, 0).scale(0.02f), 3));
		fold(88, 0, 0, SIZE, 3);
		scene.lifetime(scene.age() + 5);
		int age = age();
		Tasks.later(3, () -> {
			if (!isOver() && age() >= age) {
				book.to(place, xf -> xf.rotY(yaw).scale(SIZE), 1);
				Sfx.play(level, place, SoundEvents.CHISELED_BOOKSHELF_INSERT, 1.4f, 0.6f);
				Sfx.play(level, place, City.sound("block.wood.place"), 1f, 0.7f);
				Fx.ring(level, place, 1.4, PAPER, 8);
			}
		});
	}

	@Override
	protected void end(boolean cut) {
		if (scene != null && !shut) {
			scene.stop();
		}
		book.back();
	}
}
