package com.civilcraft.items.ability.city;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Film;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.List;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** The doorway the Key to the City opens: a key turns in the air, two posts come up, an arch folds over them and between them is the Capitol. */
final class CityGate {
	private static final int GOLD = 0xFFD36B;
	private static final int BLUE = 0x6FB8FF;
	/** In blocks at size 1: from the middle to a post, half the opening, the top of the posts and the top of the light. */
	private static final double POST = 7.9 / 16;
	private static final double HALF = 6.1 / 16;
	private static final double HINGE = 23.6 / 16;
	private static final double LIGHT = 29.9 / 16;
	private static final double TOP = 34.4 / 16;
	private static final float KEY = 0.95f;
	private static final int TURNS = 8;
	private static final int RISES = 14;
	private static final int FOLDS = 18;
	/** The tick from which somebody can walk in. */
	static final int OPEN = 26;

	private final ServerLevel level;
	private final Vec3 foot;
	private final Direction front;
	private final float size;
	private final Scene scene;
	private final Scene sign;
	private final TextDisplayElement words;
	private final ItemDisplayElement[] posts = new ItemDisplayElement[2];
	private @Nullable ItemDisplayElement arch;
	private @Nullable Film film;
	private boolean shut;

	/** {@code front} looks at whoever turned the key. */
	CityGate(ServerLevel level, Vec3 foot, Direction front, float size) {
		this.level = level;
		this.foot = foot;
		this.front = front;
		this.size = size;
		scene = Scene.at(level, foot).budget(SceneVfx.Kind.ESSENTIAL, 6).javaOnly();
		ItemDisplayElement key = scene.add(Displays.viewRange(Parts.thing(City.KEY, key(0.8, 0, 0.1f)), 1f));
		scene.at(1, () -> scene.tween(key, Parts.own(key(0.8, 0, KEY)), 4));
		scene.at(5, () -> scene.tween(key, Parts.own(key(0.3, 0, KEY)), 3));
		scene.at(TURNS, () -> {
			scene.tween(key, Parts.own(key(0.3, 90, KEY)), 4);
			click();
		});
		scene.at(RISES, () -> {
			scene.tween(key, Parts.own(key(1.2, 90, 0.02f)), 6);
			rise();
		});
		scene.at(RISES + 7, () -> scene.remove(key));
		scene.at(FOLDS, this::fold);
		scene.at(OPEN - 2, this::open);
		scene.start();
		words = Displays.billboard(Displays.fullBright(Displays.text(Txt.of("&6&lThe Capitol"), Xf.identity().scale(0.02f))), Display.BillboardConstraints.VERTICAL);
		words.setBackground(0);
		words.setShadow(true);
		sign = Scene.at(level, foot.add(0, TOP * size + 0.12, 0)).budget(SceneVfx.Kind.COSMETIC, 1);
		sign.add(Displays.viewRange(words, 0.8f));
		sign.at(OPEN, () -> sign.tween(words, Xf.identity().scale(1.5f), 6));
		sign.start();
	}

	double half() {
		return HALF * size;
	}

	double high() {
		return LIGHT * size;
	}

	boolean isGone() {
		return scene.isEnded();
	}

	Vec3 middle() {
		return foot.add(0, 1.1, 0);
	}

	private Xf at(double x, double y, double out) {
		return Xf.at(front.getCounterClockWise().getUnitVec3().scale(x).add(front.getUnitVec3().scale(out)).add(0, y, 0)).rotY(-front.toYRot());
	}

	/** The key points into the lock that is not there, and it turns about its own length. */
	private Xf key(double out, float turn, float big) {
		return at(0, 1.25, out).rotX(-90).rotY(turn).scale(big).pivot(0, 0.375f, 0);
	}

	private Xf post(int side, float up) {
		return at(side * POST * size, 0, 0).scale(size, size * up, size);
	}

	private Xf arch(float folded, float big) {
		return at(0, HINGE * size, 0).rotX(folded).scale(big);
	}

	private void click() {
		Vec3 lock = foot.add(0, 1.25, 0);
		Sfx.play(level, lock, SoundEvents.VAULT_INSERT_ITEM, 1f, 0.9f);
		Sfx.play(level, lock, SoundEvents.LEVER_CLICK, 0.9f, 0.7f);
		Fx.burst(level, lock, 1.1, GOLD, 8, 12, "spark");
		level.sendParticles(ParticleTypes.WAX_ON, lock.x, lock.y, lock.z, 10, 0.25, 0.25, 0.25, 2);
	}

	private void rise() {
		film = Film.hang(scene, new Vec3(0, high() / 2 + 0.01, 0), front, half() * 2, high(), false, Film.View.of(null));
		for (int i = 0; i < 2; i++) {
			int side = i * 2 - 1;
			ItemDisplayElement post = scene.add(Displays.viewRange(Parts.lit("gate_post", post(side, 0.02f)), 1.4f));
			posts[i] = post;
			scene.at(RISES + 1, () -> scene.tween(post, post(side, 1.06f), 5));
			scene.at(RISES + 6, () -> scene.tween(post, post(side, 1), 2));
			Vec3 at = foot.add(front.getCounterClockWise().getUnitVec3().scale(side * POST * size));
			level.sendParticles(ParticleTypes.DUST_PLUME, at.x, at.y + 0.1, at.z, 12, 0.2, 0.05, 0.2, 0.05);
		}
		Sfx.play(level, foot, SoundEvents.PISTON_EXTEND, 0.7f, 0.7f);
		Sfx.play(level, foot, SoundEvents.VAULT_OPEN_SHUTTER, 1.2f, 0.7f);
	}

	private void fold() {
		ItemDisplayElement head = scene.add(Displays.viewRange(Parts.lit("gate_arch", arch(-170, size * 0.3f)), 1.4f));
		arch = head;
		scene.at(FOLDS + 1, () -> scene.tween(head, arch(12, size), 5));
		scene.at(FOLDS + 6, () -> scene.tween(head, arch(0, size), 2));
		Sfx.play(level, foot.add(0, HINGE * size, 0), SoundEvents.IRON_DOOR_OPEN, 0.8f, 0.8f);
	}

	private void open() {
		if (film == null || shut) {
			return;
		}
		film.open(8);
		film.burst();
		film.live(List.of());
		scene.every(12, this::forBedrock);
		Fx.ring(level, foot.add(0, 0.1, 0), 3.2, GOLD, 16);
		Fx.burst(level, middle(), 2.4, BLUE, 14, 20, "star4");
		Sfx.play(level, middle(), SoundEvents.BEACON_ACTIVATE, 1f, 1.2f);
		Sfx.play(level, middle(), SoundEvents.BELL_RESONATE, 0.7f, 1.2f);
		Sfx.risingChime(level, middle(), 6, 2, 0.9f);
	}

	/** The seconds that are left, under the name. */
	void count(int seconds) {
		words.setText(Txt.of("&6&lThe Capitol\n&7" + seconds + "s"));
		sign.touch();
	}

	/** Somebody goes through. */
	void ripple() {
		if (film != null) {
			film.burst();
		}
		Sfx.play(level, middle(), SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 0.9f);
	}

	/** The frame in gold dust for those who see no displays. The film shows them the light itself. */
	private void forBedrock() {
		if (Viewers.bedrockNear(level, foot).isEmpty()) {
			return;
		}
		Vec3 right = front.getCounterClockWise().getUnitVec3(), up = foot.add(0, HINGE * size, 0);
		double post = POST * size;
		for (int side = -1; side <= 1; side += 2) {
			Vec3 at = foot.add(right.scale(side * post));
			Viewers.line(level, at, at.add(0, HINGE * size, 0), Viewers.dust(GOLD, 1.4f), 0.25);
		}
		for (int i = 0; i <= 14; i++) {
			double a = Math.PI * i / 14;
			Viewers.particle(level, up.add(right.scale(Math.cos(a) * post)).add(0, Math.sin(a) * post, 0), Viewers.dust(GOLD, 1.4f), 1, 0, 0, 0, 0);
		}
	}

	/** The light goes out, the arch folds up and the posts sink into the ground. */
	void shut() {
		if (shut || scene.isEnded()) {
			sign.stop();
			return;
		}
		shut = true;
		if (film == null || arch == null) {
			scene.stop();
			sign.stop();
			return;
		}
		film.shut(6);
		sign.tween(words, Xf.identity().scale(0.02f), 5);
		sign.lifetime(sign.age() + 6);
		int now = scene.age();
		scene.at(now + 5, () -> scene.tween(arch, arch(-170, size * 0.05f), 6));
		scene.at(now + 9, () -> {
			for (int i = 0; i < 2; i++) {
				scene.tween(posts[i], post(i * 2 - 1, 0.02f), 6);
			}
		});
		scene.lifetime(now + 16);
		Sfx.play(level, middle(), SoundEvents.VAULT_CLOSE_SHUTTER, 1.2f, 0.7f);
		Sfx.play(level, middle(), SoundEvents.IRON_DOOR_CLOSE, 0.8f, 0.8f);
	}
}
