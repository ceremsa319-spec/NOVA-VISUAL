from pathlib import Path
import json
import struct
import zlib
import shutil

# ============================================================
# NOVA VISUALS 0.6.0 REBIRTH
# Minecraft 1.21.11 Fabric
# Java 21
# ============================================================

root = Path("NOVA-Visuals")

if root.exists():
    shutil.rmtree(root)

root.mkdir(parents=True)


def write(path, text):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text.strip() + "\n", encoding="utf-8")


def java(name, text):
    write("src/main/java/dev/nova/" + name + ".java", text)


# ============================================================
# GRADLE
# ============================================================

write("settings.gradle", r'''
pluginManagement {
    repositories {
        maven {
            name = 'Fabric'
            url = 'https://maven.fabricmc.net/'
        }
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'NOVA-Visuals'
''')

write("gradle.properties", r'''
org.gradle.jvmargs=-Xmx3G
org.gradle.parallel=true
org.gradle.configuration-cache=false
''')

write("build.gradle", r'''
plugins {
    id 'fabric-loom' version '1.14-SNAPSHOT'
}

group = 'dev.nova'

// Keep the existing GitHub Actions artifact path.
version = '0.1.0'

base {
    archivesName = 'nova-visuals'
}

repositories {
    mavenCentral()
    maven {
        url = 'https://maven.fabricmc.net/'
    }
}

dependencies {
    minecraft "com.mojang:minecraft:1.21.11"
    mappings loom.officialMojangMappings()

    modImplementation "net.fabricmc:fabric-loader:0.18.4"
    modImplementation "net.fabricmc.fabric-api:fabric-api:0.141.3+1.21.11"
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

tasks.withType(JavaCompile).configureEach {
    options.encoding = 'UTF-8'
    options.release = 21
}
''')

metadata = {
    "schemaVersion": 1,
    "id": "novavisuals",
    "version": "0.6.0",
    "name": "NOVA Visuals",
    "description": "REBIRTH - Client visual customization",
    "authors": ["NOVA"],
    "environment": "client",
    "license": "All-Rights-Reserved",
    "icon": "assets/novavisuals/icon.png",
    "entrypoints": {
        "client": ["dev.nova.NovaClient"]
    },
    "depends": {
        "fabricloader": ">=0.18.4",
        "minecraft": "1.21.11",
        "java": ">=21",
        "fabric-api": "*"
    }
}

write(
    "src/main/resources/fabric.mod.json",
    json.dumps(metadata, indent=4, ensure_ascii=False)
)

# ============================================================
# ORIGINAL NOVA ICON
# ============================================================

def png_chunk(name, data):
    return (
        struct.pack(">I", len(data))
        + name
        + data
        + struct.pack(
            ">I",
            zlib.crc32(name + data) & 0xffffffff
        )
    )


def create_icon():
    size = 128
    raw = bytearray()

    for y in range(size):
        raw.append(0)

        for x in range(size):
            dx = abs(x - 64)
            dy = abs(y - 64)

            r = 10 + y // 13
            g = 10 + y // 15
            b = 17 + y // 6

            if dx + dy < 55:
                b += 12

            left = 30 <= x <= 41 and 30 <= y <= 98
            right = 86 <= x <= 97 and 30 <= y <= 98

            diagonal = (
                30 <= y <= 98
                and abs(x - (35 + (y - 30) * 0.82)) < 7
            )

            if left or right or diagonal:
                r, g, b = 240, 238, 255

            if abs(x - 99) + abs(y - 23) <= 8:
                r, g, b = 188, 149, 255

            raw.extend((r, g, b, 255))

    header = struct.pack(
        ">IIBBBBB",
        size,
        size,
        8,
        6,
        0,
        0,
        0
    )

    data = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + png_chunk(b"IEND", b"")
    )

    icon = root / "src/main/resources/assets/novavisuals/icon.png"
    icon.parent.mkdir(parents=True, exist_ok=True)
    icon.write_bytes(data)


create_icon()

# ============================================================
# CONFIGURATION
# ============================================================

java("NovaConfig", r'''
package dev.nova;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Properties;
import java.awt.Color;

import net.fabricmc.loader.api.FabricLoader;

public final class NovaConfig {

    public static final String VERSION = "0.6.0";

    public static final String[] CATEGORIES = {
        "Бой",
        "Движение",
        "Игрок",
        "Графика",
        "Мир",
        "Косметика",
        "Интерфейс",
        "Темы",
        "Настройки"
    };

    public static final String[] NAMES = {
        "Частицы удара",
        "Цель и HP",
        "Эффект урона",
        "Кольца удара",
        "Крит. звёзды",

        "Круги прыжка",
        "След движения",
        "Приземление",
        "Частицы бега",
        "Шаги",
        "Спираль",

        "Эффект смерти",
        "Лечение",
        "Низкое HP",
        "Аура",

        "Прицел",
        "Рамка экрана",
        "Точка",
        "Светлячки",

        "Звёзды",
        "Снег",
        "Искры",
        "Лёгкий туман",

        "Нимб",
        "Крылья",
        "Корона",
        "Орбита",
        "Сердце",
        "Галактика",

        "Логотип",
        "Список функций",
        "Клавиши",
        "Координаты",
        "Броня",
        "Эффекты",
        "Скорость",
        "Часы",
        "Здоровье"
    };

    public static final int[][] MODULES = {
        {0,1,2,3,4},
        {5,6,7,8,9,10},
        {11,12,13,14},
        {15,16,17,18},
        {19,20,21,22},
        {23,24,25,26,27,28},
        {29,30,31,32,33,34,35,36,37},
        {},
        {}
    };

    public static final int COUNT = NAMES.length;

    public static final boolean[] enabled = new boolean[COUNT];
    public static final boolean[] custom = new boolean[COUNT];

    public static final int[] strength = new int[COUNT];
    public static final int[] mode = new int[COUNT];

    public static final int[] colors = new int[COUNT + 4];
    public static final boolean[] rainbow = new boolean[COUNT + 4];

    public static final String[] GROUPS = {
        "Меню клиента",
        "Визуальные эффекты",
        "Интерфейс HUD",
        "Частицы"
    };

    public static final int[] PALETTE = {
        0xFFFFFF, 0xC3A3FF, 0x9972FF,
        0x7BDFFF, 0x61FFBA, 0xBDFF68,
        0xFFE276, 0xFFAA61, 0xFF646F,
        0xFF85C3, 0xFF66FF, 0x789CFF
    };

    public static int opacity = 92;
    public static int rgbSpeed = 4;
    public static int budget = 100;

    public static boolean animations = true;
    public static boolean shadows = true;
    public static boolean notifications = true;

    private static final Path FILE =
        FabricLoader.getInstance()
            .getConfigDir()
            .resolve("nova-rebirth.properties");

    public static int clamp(int value, int min, int max) {
        return Math.max(min, Math.min(max, value));
    }

    public static int alpha(int c, int a) {
        return (clamp(a,0,255) << 24) | (c & 0xFFFFFF);
    }

    public static int group(int id) {
        if (id == 1 || id == 15 || id == 16 ||
            id == 17 || id >= 29) {
            return 2;
        }

        if (id <= 4 || id == 11 || id == 12 ||
            (id >= 18 && id <= 22)) {
            return 3;
        }

        return 1;
    }

    public static int source(int id) {
        return custom[id] ? id + 4 : group(id);
    }

    public static int color(int index, int offset) {
        if (rainbow[index]) {
            double time = System.currentTimeMillis() / 1000.0;

            float hue = (float)(
                (time * rgbSpeed * 0.035
                + offset / 360.0) % 1.0
            );

            return Color.HSBtoRGB(hue, 0.62f, 1.0f);
        }

        return 0xFF000000 | colors[index];
    }

    public static int fx(int id, int offset) {
        return color(source(id),offset);
    }

    public static int ui(int offset) {
        return color(0,offset);
    }

    public static int contrast(int c) {
        int r = (c >> 16) & 255;
        int g = (c >> 8) & 255;
        int b = c & 255;

        return (r*299 + g*587 + b*114 > 150000)
            ? 0xFF111117
            : 0xFFFFFFFF;
    }

    public static void defaults() {
        Arrays.fill(enabled,false);
        Arrays.fill(custom,false);
        Arrays.fill(strength,5);
        Arrays.fill(mode,0);
        Arrays.fill(rainbow,false);
        Arrays.fill(colors,0xFFFFFF);

        colors[0] = 0xFFFFFF;
        colors[1] = 0xB591FF;
        colors[2] = 0xEBEBFF;
        colors[3] = 0xFFFFFF;

        int[] active = {
            0,1,2,5,6,7,11,12,
            15,18,29,31,32,33,34,35
        };

        for (int id : active) {
            enabled[id] = true;
        }

        strength[0] = 4;
        strength[5] = 6;
        strength[6] = 3;
        strength[18] = 3;

        for (int i=0;i<COUNT;i++) {
            colors[i+4] = colors[group(i)];
        }

        opacity = 92;
        rgbSpeed = 4;
        budget = 100;
        animations = true;
        shadows = true;
        notifications = true;
    }

    public static void save() {
        try {
            Properties p = new Properties();

            for (int i=0;i<COUNT;i++) {
                p.setProperty("enabled."+i, ""+enabled[i]);
                p.setProperty("custom."+i, ""+custom[i]);
                p.setProperty("strength."+i, ""+strength[i]);
                p.setProperty("mode."+i, ""+mode[i]);
            }

            for (int i=0;i<colors.length;i++) {
                p.setProperty("color."+i, ""+colors[i]);
                p.setProperty("rainbow."+i, ""+rainbow[i]);
            }

            p.setProperty("opacity",""+opacity);
            p.setProperty("rgbSpeed",""+rgbSpeed);
            p.setProperty("budget",""+budget);
            p.setProperty("animations",""+animations);
            p.setProperty("shadows",""+shadows);
            p.setProperty("notifications",""+notifications);

            Files.createDirectories(FILE.getParent());

            try (var out = Files.newOutputStream(FILE)) {
                p.store(out,"NOVA Visuals REBIRTH");
            }
        } catch (Exception e) {
            System.err.println("[NOVA] Save error: "+e);
        }
    }

    private static int number(
        Properties p,
        String key,
        int fallback,
        int min,
        int max
    ) {
        try {
            return clamp(
                Integer.parseInt(
                    p.getProperty(key,""+fallback)
                ),
                min,
                max
            );
        } catch (Exception ignored) {
            return fallback;
        }
    }

    public static void load() {
        defaults();

        if (!Files.exists(FILE)) {
            save();
            return;
        }

        try {
            Properties p = new Properties();

            try (var input = Files.newInputStream(FILE)) {
                p.load(input);
            }

            for (int i=0;i<COUNT;i++) {
                enabled[i] = Boolean.parseBoolean(
                    p.getProperty("enabled."+i,""+enabled[i])
                );

                custom[i] = Boolean.parseBoolean(
                    p.getProperty("custom."+i,"false")
                );

                strength[i] = number(
                    p,"strength."+i,strength[i],1,10
                );

                mode[i] = number(
                    p,"mode."+i,0,0,2
                );
            }

            for (int i=0;i<colors.length;i++) {
                colors[i] = number(
                    p,"color."+i,colors[i],0,0xFFFFFF
                );

                rainbow[i] = Boolean.parseBoolean(
                    p.getProperty("rainbow."+i,"false")
                );
            }

            opacity = number(p,"opacity",92,45,100);
            rgbSpeed = number(p,"rgbSpeed",4,1,10);
            budget = number(p,"budget",100,20,200);

            animations = Boolean.parseBoolean(
                p.getProperty("animations","true")
            );

            shadows = Boolean.parseBoolean(
                p.getProperty("shadows","true")
            );

            notifications = Boolean.parseBoolean(
                p.getProperty("notifications","true")
            );

        } catch (Exception e) {
            System.err.println("[NOVA] Load error: "+e);
        }
    }
}
''')

# ============================================================
# RENDERING UTILITIES
# ============================================================

java("NovaRender", r'''
package dev.nova;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;

import static dev.nova.NovaConfig.*;

public final class NovaRender {

    public static void rounded(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int radius,
        int color
    ) {
        if (w <= 0 || h <= 0) return;

        int r = Math.max(
            0,
            Math.min(radius,Math.min(w/2,h/2))
        );

        if (r == 0) {
            g.fill(x,y,x+w,y+h,color);
            return;
        }

        g.fill(x,y+r,x+w,y+h-r,color);

        for (int i=0;i<r;i++) {
            double dy = r-i-0.5;

            int inset = (int)Math.round(
                r-Math.sqrt(
                    Math.max(0,r*r-dy*dy)
                )
            );

            g.fill(
                x+inset,y+i,
                x+w-inset,y+i+1,
                color
            );

            g.fill(
                x+inset,y+h-i-1,
                x+w-inset,y+h-i,
                color
            );
        }
    }

    public static void glow(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int color
    ) {
        if (!shadows) return;

        for (int i=4;i>0;i--) {
            rounded(
                g,
                x-i,y-i,
                w+i*2,h+i*2,
                5+i,
                alpha(color,4+(4-i)*3)
            );
        }
    }

    public static void panel(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h
    ) {
        if (shadows) {
            rounded(
                g,x-1,y+2,w+2,h+1,
                7,0x48000000
            );
        }

        rounded(
            g,x,y,w,h,6,
            alpha(0x44444F,opacity*2)
        );

        rounded(
            g,x+1,y+1,w-2,h-2,5,
            alpha(0x0C0C12,opacity*2+30)
        );

        if (w > 14) {
            g.fill(
                x+7,y+1,x+w-7,y+2,
                0x19FFFFFF
            );
        }
    }

    public static void text(
        GuiGraphics g,
        String value,
        int x,
        int y,
        int color
    ) {
        g.drawString(
            Minecraft.getInstance().font,
            value,
            x,y,color,false
        );
    }

    public static int width(String s) {
        return Minecraft.getInstance().font.width(s);
    }

    public static String fit(String value,int maxWidth) {
        if (width(value) <= maxWidth) return value;

        String s = value;

        while (!s.isEmpty() && width(s+"..") > maxWidth) {
            s = s.substring(0,s.length()-1);
        }

        return s+"..";
    }

    public static void logo(
        GuiGraphics g,
        int x,
        int y,
        int color
    ) {
        for (int i=-5;i<=5;i++) {
            int half = (int)Math.round(
                5*Math.pow(1-Math.abs(i)/5.0,2)
            );

            g.fill(
                x-half,y+i,
                x+half+1,y+i+1,
                color
            );
        }

        g.fill(
            x-1,y-1,x+2,y+2,
            0xFFFFFFFF
        );
    }

    public static void toggle(
        GuiGraphics g,
        int x,
        int y,
        float value,
        int color
    ) {
        rounded(
            g,x,y,20,10,5,
            value > 0.5f
                ? alpha(color,200)
                : 0xFF3A3A43
        );

        int px = x+2+Math.round(value*10);

        rounded(
            g,px,y+2,6,6,3,
            value > 0.5f
                ? contrast(color)
                : 0xFFAAAAAF
        );
    }

    public static void bar(
        GuiGraphics g,
        int x,
        int y,
        int w,
        double fraction,
        int color
    ) {
        double v = Math.max(0,Math.min(1,fraction));

        rounded(g,x,y,w,5,2,0xFF30303A);

        int amount = (int)Math.round(w*v);

        if (amount > 0) {
            rounded(g,x,y,amount,5,2,color);
        }

        rounded(
            g,x+amount-2,y-1,
            5,7,2,0xFFFFFFFF
        );
    }
}
''')

# ============================================================
# CLIENT ENTRYPOINT
# ============================================================

java("NovaClient", r'''
package dev.nova;

import org.lwjgl.glfw.GLFW;

import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;

import static dev.nova.NovaConfig.*;

public final class NovaClient implements ClientModInitializer {

    public static LivingEntity target;
    public static long targetTime;

    public static long damageTime;

    private boolean rightShift;
    private boolean previousGround;
    private boolean previousDead;

    private float previousHealth;
    private Object lastPlayer;
    private Object lastWorld;

    @Override
    public void onInitializeClient() {
        NovaConfig.load();

        ClientTickEvents.END_CLIENT_TICK.register(this::tick);

        HudElementRegistry.addLast(
            Identifier.fromNamespaceAndPath(
                "novavisuals","rebirth"
            ),
            (graphics,delta) -> NovaHud.render(graphics)
        );

        AttackEntityCallback.EVENT.register(
            (player,world,hand,entity,hitResult) -> {
                Minecraft mc = Minecraft.getInstance();

                if (player == mc.player &&
                    world == mc.level &&
                    entity instanceof LivingEntity living) {

                    target = living;
                    targetTime = System.currentTimeMillis();

                    double x = entity.getX();
                    double y = entity.getY()
                        + entity.getBbHeight()*0.55;
                    double z = entity.getZ();

                    if (enabled[0]) {
                        NovaEffects.burst(
                            0,x,y,z,
                            6+strength[0]*3
                        );
                    }

                    if (enabled[3]) {
                        NovaEffects.ring(
                            3,x,y,z,
                            0.4+strength[3]*0.06,
                            22+strength[3]*2
                        );
                    }

                    if (enabled[4] &&
                        !player.onGround() &&
                        player.getDeltaMovement().y < 0) {

                        NovaEffects.star(4,x,y,z);
                    }
                }

                return InteractionResult.PASS;
            }
        );

        System.out.println(
            "[NOVA] REBIRTH 0.6.0 initialized"
        );
    }

    private void tick(Minecraft mc) {
        boolean key = GLFW.glfwGetKey(
            mc.getWindow().handle(),
            GLFW.GLFW_KEY_RIGHT_SHIFT
        ) == GLFW.GLFW_PRESS;

        if (key && !rightShift && mc.player != null) {
            if (mc.screen instanceof NovaScreen) {
                NovaConfig.save();
                mc.setScreen(null);
            } else if (mc.screen == null) {
                mc.setScreen(new NovaScreen());
            }
        }

        rightShift = key;

        if (mc.player == null || mc.level == null) {
            lastPlayer = null;
            lastWorld = null;
            target = null;
            NovaEffects.clear();
            return;
        }

        var p = mc.player;

        if (lastPlayer != p || lastWorld != mc.level) {
            lastPlayer = p;
            lastWorld = mc.level;

            previousGround = p.onGround();
            previousHealth = p.getHealth();
            previousDead = !p.isAlive();

            target = null;
            NovaEffects.clear();
            return;
        }

        if (mc.isPaused()) return;

        NovaEffects.beginTick();

        float health = p.getHealth();
        boolean ground = p.onGround();
        boolean dead = !p.isAlive();

        if (!dead) {
            if (health < previousHealth) {
                damageTime = System.currentTimeMillis();
            }

            if (health > previousHealth && enabled[12]) {
                NovaEffects.burst(
                    12,p.getX(),p.getY()+1,p.getZ(),
                    4+strength[12]*2
                );
            }

            if (previousGround && !ground &&
                p.getDeltaMovement().y > 0.05 &&
                enabled[5]) {

                NovaEffects.wave(
                    5,p.getX(),p.getY(),p.getZ()
                );
            }

            if (!previousGround && ground && enabled[7]) {
                NovaEffects.wave(
                    7,p.getX(),p.getY(),p.getZ()
                );
            }

            NovaEffects.tick(mc);
        }

        if (dead && !previousDead && enabled[11]) {
            NovaEffects.burst(
                11,p.getX(),p.getY()+1,p.getZ(),
                15+strength[11]*5
            );
        }

        previousHealth = health;
        previousGround = ground;
        previousDead = dead;

        if (System.currentTimeMillis()-targetTime > 5000) {
            target = null;
        }
    }
}
''')

# ============================================================
# WORLD EFFECTS
# ============================================================

java("NovaEffects", r'''
package dev.nova;

import java.util.ArrayList;
import java.util.Random;

import net.minecraft.client.Minecraft;
import net.minecraft.core.particles.DustParticleOptions;

import static dev.nova.NovaConfig.*;

public final class NovaEffects {

    private static final Random R = new Random();
    private static final double TAU = Math.PI*2;

    private static int used;
    private static int ticks;

    private static double lastX;
    private static double lastY;
    private static double lastZ;

    private static boolean positionReady;

    private static final ArrayList<Wave> waves =
        new ArrayList<>();

    private static final class Wave {
        int id;
        int age;

        double x;
        double y;
        double z;

        Wave(int id,double x,double y,double z) {
            this.id=id;
            this.x=x;
            this.y=y;
            this.z=z;
        }
    }

    public static void clear() {
        waves.clear();
        used=0;
        ticks=0;
        positionReady=false;
    }

    public static void beginTick() {
        used=0;
        ticks++;
    }

    private static void dust(
        int id,
        double x,
        double y,
        double z,
        int offset,
        float size
    ) {
        if (!enabled[id] || used >= budget) return;

        Minecraft mc = Minecraft.getInstance();

        if (mc.level == null) return;

        used++;

        float scale = switch (mode[id]) {
            case 1 -> 0.65f;
            case 2 -> 1.25f;
            default -> 1.0f;
        };

        float finalSize = Math.max(
            0.15f,
            Math.min(2.0f,size*scale)
        );

        mc.level.addParticle(
            new DustParticleOptions(
                fx(id,offset) & 0xFFFFFF,
                finalSize
            ),
            x,y,z,
            0,0.001,0
        );
    }

    public static void wave(
        int id,
        double x,
        double y,
        double z
    ) {
        if (waves.size() >= 6) {
            waves.remove(0);
        }

        waves.add(new Wave(id,x,y,z));
    }

    public static void ring(
        int id,
        double x,
        double y,
        double z,
        double radius,
        int count
    ) {
        for (int i=0;i<count && used<budget;i++) {
            double a = i*TAU/count;

            dust(
                id,
                x+Math.cos(a)*radius,
                y+0.025,
                z+Math.sin(a)*radius,
                i*360/count,
                0.48f
            );
        }
    }

    public static void star(
        int id,
        double x,
        double y,
        double z
    ) {
        int points = 10;

        for (int i=0;i<points;i++) {
            double a = TAU*i/points-Math.PI/2;
            double b = TAU*(i+1)/points-Math.PI/2;

            double r1 = i%2==0 ? 0.55 : 0.23;
            double r2 = i%2==0 ? 0.23 : 0.55;

            r1 *= 0.6+strength[id]*0.08;
            r2 *= 0.6+strength[id]*0.08;

            for (int j=0;j<3;j++) {
                double t = j/3.0;

                double dx =
                    Math.cos(a)*r1*(1-t)
                    +Math.cos(b)*r2*t;

                double dy =
                    Math.sin(a)*r1*(1-t)
                    +Math.sin(b)*r2*t;

                dust(
                    id,x+dx,y+dy,z,
                    i*36,0.55f
                );
            }
        }
    }

    public static void burst(
        int id,
        double x,
        double y,
        double z,
        int count
    ) {
        for (int i=0;i<count && used<budget;i++) {
            double a = R.nextDouble()*TAU;
            double radius = 0.13+R.nextDouble()*0.52;

            double dx = Math.cos(a)*radius;
            double dz = Math.sin(a)*radius;
            double dy = R.nextDouble()*0.9-0.25;

            if (mode[id]==1) {
                dy = Math.sin(a*3)*0.28;
            }

            if (mode[id]==2) {
                radius *= 1.45;
                dx = Math.cos(a)*radius;
                dz = Math.sin(a)*radius;
            }

            dust(
                id,x+dx,y+dy,z+dz,
                i*360/Math.max(1,count),
                0.45f+R.nextFloat()*0.3f
            );
        }
    }

    public static void tick(Minecraft mc) {
        var p = mc.player;

        if (p==null || mc.level==null) return;

        double x=p.getX();
        double y=p.getY();
        double z=p.getZ();

        double time=ticks*0.12;

        double speed=Math.hypot(
            p.getDeltaMovement().x,
            p.getDeltaMovement().z
        );

        var iterator=waves.iterator();

        while (iterator.hasNext()) {
            Wave w=iterator.next();

            if (!enabled[w.id] || w.age>12) {
                iterator.remove();
                continue;
            }

            if (w.age==0 || w.age==5 || w.age==10) {
                double progress=w.age/10.0;

                double eased=
                    1-Math.pow(1-progress,2);

                double radius=
                    0.25+eased*(
                        0.55+strength[w.id]*0.11
                    );

                if (w.id==7) {
                    radius*=0.8;
                }

                ring(
                    w.id,w.x,w.y,w.z,
                    radius,
                    26+strength[w.id]*2
                );
            }

            w.age++;
        }

        if (!positionReady) {
            lastX=x;
            lastY=y;
            lastZ=z;
            positionReady=true;
        }

        double distance=Math.sqrt(
            (x-lastX)*(x-lastX)
            +(y-lastY)*(y-lastY)
            +(z-lastZ)*(z-lastZ)
        );

        // Movement trail

        if (enabled[6] && distance>0.035 && distance<3) {
            int count=1+strength[6]/3;

            for (int i=0;i<count;i++) {
                double t=i/(double)count;

                dust(
                    6,
                    lastX+(x-lastX)*t,
                    lastY+(y-lastY)*t+0.08,
                    lastZ+(z-lastZ)*t,
                    ticks*7+i*12,
                    0.46f
                );
            }
        }

        // Sprint particles

        if (enabled[8] && p.isSprinting() && speed>0.07) {
            int count=1+strength[8]/4;

            for (int i=0;i<count;i++) {
                dust(
                    8,
                    x+R.nextGaussian()*0.12,
                    y+0.1+R.nextDouble()*0.2,
                    z+R.nextGaussian()*0.12,
                    ticks*5+i*30,
                    0.5f
                );
            }
        }

        // Footsteps

        if (enabled[9] && p.onGround() &&
            speed>0.05 && ticks%5==0) {

            double yaw=Math.toRadians(p.getYRot());

            double side=ticks%10==0 ? 0.14 : -0.14;

            for (int i=0;i<2+strength[9]/3;i++) {
                dust(
                    9,
                    x+Math.cos(yaw)*side,
                    y+0.035,
                    z+Math.sin(yaw)*side,
                    i*50,0.45f
                );
            }
        }

        // Double helix

        if (enabled[10]) {
            double height=(ticks%25)/25.0*1.9;

            for (int i=0;i<2;i++) {
                double a=time*2+i*Math.PI;
                double radius=0.25+strength[10]*0.035;

                dust(
                    10,
                    x+Math.cos(a)*radius,
                    y+height,
                    z+Math.sin(a)*radius,
                    i*180+ticks*5,
                    0.52f
                );
            }
        }

        // Player aura

        if (enabled[14] && ticks%2==0) {
            int count=1+strength[14]/3;

            for (int i=0;i<count;i++) {
                double a=R.nextDouble()*TAU;

                dust(
                    14,
                    x+Math.cos(a)*0.53,
                    y+R.nextDouble()*1.9,
                    z+Math.sin(a)*0.53,
                    ticks*5+i*35,
                    0.42f
                );
            }
        }

        // Fireflies

        if (enabled[18] && ticks%3==0) {
            int count=1+strength[18]/4;

            for (int i=0;i<count;i++) {
                double a=R.nextDouble()*TAU;
                double radius=2+R.nextDouble()*4;

                dust(
                    18,
                    x+Math.cos(a)*radius,
                    y+R.nextDouble()*3.2,
                    z+Math.sin(a)*radius,
                    ticks*4+i*45,
                    0.58f
                );
            }
        }

        // Ambient stars

        if (enabled[19] && ticks%3==0) {
            for (int i=0;i<1+strength[19]/3;i++) {
                dust(
                    19,
                    x+R.nextGaussian()*5,
                    y+3+R.nextDouble()*5,
                    z+R.nextGaussian()*5,
                    i*45+ticks,
                    0.4f
                );
            }
        }

        // Snow particles

        if (enabled[20]) {
            for (int i=0;i<1+strength[20]/3;i++) {
                dust(
                    20,
                    x+R.nextGaussian()*3,
                    y+R.nextDouble()*5,
                    z+R.nextGaussian()*3,
                    i*15,
                    0.45f
                );
            }
        }

        // Sparks

        if (enabled[21] && ticks%2==0) {
            for (int i=0;i<1+strength[21]/4;i++) {
                dust(
                    21,
                    x+R.nextGaussian()*2.5,
                    y+R.nextDouble()*1.5,
                    z+R.nextGaussian()*2.5,
                    ticks*6+i*50,
                    0.65f
                );
            }
        }

        // Ground mist particles

        if (enabled[22] && ticks%3==0) {
            for (int i=0;i<1+strength[22]/3;i++) {
                dust(
                    22,
                    x+R.nextGaussian()*2.5,
                    y+R.nextDouble()*0.22,
                    z+R.nextGaussian()*2.5,
                    i*25,
                    0.9f
                );
            }
        }

        lastX=x;
        lastY=y;
        lastZ=z;

        if (mc.options.getCameraType().isFirstPerson()) {
            return;
        }

        double yaw=Math.toRadians(p.getYRot());

        double sideX=Math.cos(yaw);
        double sideZ=Math.sin(yaw);

        double backX=Math.sin(yaw);
        double backZ=-Math.cos(yaw);

        // Halo

        if (enabled[23] && ticks%4==0) {
            ring(
                23,x,y+2.12,z,
                0.22+strength[23]*0.025,
                18+strength[23]
            );
        }

        // Particle wings

        if (enabled[24] && ticks%3==0) {
            double flap=0.3+Math.sin(time)*0.12;

            for (int side=-1;side<=1;side+=2) {
                int points=7+strength[24];

                for (int i=0;i<points;i++) {
                    double t=i/(double)(points-1);

                    double span=side*(
                        0.16+Math.sin(t*Math.PI)*0.8
                        +t*0.35
                    );

                    double back=0.18+t*flap;

                    double height=
                        1.38+Math.sin(t*Math.PI)*0.58
                        -t*0.52;

                    dust(
                        24,
                        x+sideX*span+backX*back,
                        y+height,
                        z+sideZ*span+backZ*back,
                        i*12,
                        0.52f
                    );
                }
            }
        }

        // Crown

        if (enabled[25] && ticks%4==0) {
            int points=12+strength[25]*2;

            for (int i=0;i<points;i++) {
                double a=TAU*i/points;

                dust(
                    25,
                    x+Math.cos(a)*0.32,
                    y+1.98+(i%2==0 ? 0.15 : 0),
                    z+Math.sin(a)*0.32,
                    i*360/points,
                    0.55f
                );
            }
        }

        // Orbit

        if (enabled[26]) {
            int points=2+strength[26]/3;

            for (int i=0;i<points;i++) {
                double a=time*1.7+i*TAU/points;

                dust(
                    26,
                    x+Math.cos(a)*0.86,
                    y+1+Math.sin(a*2)*0.42,
                    z+Math.sin(a)*0.86,
                    i*360/points,
                    0.67f
                );
            }
        }

        // Heart

        if (enabled[27] && ticks%5==0) {
            int points=20+strength[27]*2;

            for (int i=0;i<points;i++) {
                double a=TAU*i/points;

                double hx=
                    16*Math.pow(Math.sin(a),3)/28.0;

                double hy=(
                    13*Math.cos(a)
                    -5*Math.cos(2*a)
                    -2*Math.cos(3*a)
                    -Math.cos(4*a)
                )/28.0;

                dust(
                    27,
                    x+sideX*hx+backX*0.35,
                    y+1.3+hy,
                    z+sideZ*hx+backZ*0.35,
                    i*360/points,
                    0.5f
                );
            }
        }

        // Galaxy

        if (enabled[28] && ticks%2==0) {
            int count=3+strength[28];

            for (int i=0;i<count;i++) {
                double radius=0.2+i*0.055;
                double a=time+i*0.69;

                dust(
                    28,
                    x+Math.cos(a)*radius,
                    y+0.5+Math.sin(a)*0.25,
                    z+Math.sin(a)*radius,
                    i*360/count+ticks,
                    0.44f
                );
            }
        }
    }
}
''')

# ============================================================
# HUD
# ============================================================

java("NovaHud", r'''
package dev.nova;

import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import java.util.ArrayList;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.entity.EquipmentSlot;

import static dev.nova.NovaConfig.*;
import static dev.nova.NovaRender.*;

public final class NovaHud {

    private static float animatedHealth;
    private static int previousTarget=-1;
    private static long lastFrame;

    private static String notice="";
    private static long noticeTime;

    private static final DateTimeFormatter CLOCK =
        DateTimeFormatter.ofPattern("HH:mm:ss");

    public static void notify(String message) {
        if (!notifications) return;

        notice=message;
        noticeTime=System.currentTimeMillis();
    }

    private static void label(
        GuiGraphics g,
        String value,
        int x,
        int y,
        int color
    ) {
        int w=width(value)+14;

        panel(g,x,y,w,17);
        text(g,value,x+7,y+5,color);
    }

    private static void key(
        GuiGraphics g,
        int x,
        int y,
        int w,
        String name,
        boolean active
    ) {
        int c=fx(31,0);

        rounded(
            g,x,y,w,17,4,
            active ? alpha(c,225) : 0xCC101018
        );

        text(
            g,
            name,
            x+(w-width(name))/2,
            y+5,
            active ? contrast(c) : c
        );
    }

    private static void edges(
        GuiGraphics g,
        int w,
        int h,
        int color,
        int size
    ) {
        for (int i=0;i<size;i++) {
            int a=(color>>>24)*(size-i)/size;

            int c=alpha(color,a);

            g.fill(i,i,w-i,i+1,c);
            g.fill(i,h-i-1,w-i,h-i,c);

            g.fill(i,i,i+1,h-i,c);
            g.fill(w-i-1,i,w-i,h-i,c);
        }
    }

    public static void render(GuiGraphics g) {
        Minecraft mc=Minecraft.getInstance();

        if (mc.player==null ||
            mc.level==null ||
            mc.options.hideGui ||
            mc.screen instanceof NovaScreen) {
            return;
        }

        var p=mc.player;

        int w=g.guiWidth();
        int h=g.guiHeight();

        int cx=w/2;
        int cy=h/2;

        long now=System.currentTimeMillis();

        // Damage tint

        if (enabled[2]) {
            long elapsed=now-NovaClient.damageTime;

            if (elapsed>=0 && elapsed<450) {
                int a=(int)(
                    (1-elapsed/450.0)
                    *(20+strength[2]*8)
                );

                edges(
                    g,w,h,
                    alpha(fx(2,0),a),
                    12+strength[2]*2
                );
            }
        }

        // Low HP vignette

        if (enabled[13] &&
            p.getHealth()<=4+strength[13]) {

            int a=(int)(
                46+Math.sin(now/190.0)*18
            );

            edges(
                g,w,h,
                alpha(fx(13,0),a),
                22
            );
        }

        // Border

        if (enabled[16]) {
            int c=alpha(fx(16,0),165);

            edges(g,w,h,c,1+strength[16]/3);
        }

        // Watermark

        if (enabled[29]) {
            int ping=0;

            if (mc.getConnection()!=null) {
                var info=mc.getConnection()
                    .getPlayerInfo(p.getUUID());

                if (info!=null) {
                    ping=info.getLatency();
                }
            }

            String content=switch (mode[29]) {
                case 1 -> "NOVA";
                case 2 -> "NOVA  |  "+mc.getFps()+" FPS";
                default -> "NOVA  |  "+ping
                    +" ms  |  "+mc.getFps()+" FPS";
            };

            int boxWidth=width(content)+34;

            int x=(w-boxWidth)/2;

            glow(
                g,x,7,boxWidth,21,
                fx(29,0)
            );

            panel(g,x,7,boxWidth,21);

            logo(g,x+11,17,fx(29,0));

            text(
                g,content,
                x+22,14,
                fx(29,0)
            );
        }

        // Enabled modules

        int listBottom=7;

        if (enabled[30]) {
            ArrayList<Integer> list=new ArrayList<>();

            for (int i=0;i<29;i++) {
                if (enabled[i]) list.add(i);
            }

            list.sort(
                (a,b) -> Integer.compare(
                    width(NAMES[b]),
                    width(NAMES[a])
                )
            );

            int index=0;

            for (int id:list) {
                if (listBottom>h-35) break;

                String name=NAMES[id];

                int bw=width(name)+12;
                int x=w-bw-6;

                rounded(
                    g,x,listBottom,bw,13,
                    3,0xB8101018
                );

                int c=fx(30,index*19);

                g.fill(
                    x+bw-2,listBottom+2,
                    x+bw,listBottom+11,c
                );

                text(
                    g,name,
                    x+5,listBottom+3,c
                );

                listBottom+=15;
                index++;
            }
        }

        // Keystrokes

        if (enabled[31]) {
            int x=8;
            int y=h/2-32;

            key(
                g,x+20,y,18,
                "W",mc.options.keyUp.isDown()
            );

            key(
                g,x,y+19,18,
                "A",mc.options.keyLeft.isDown()
            );

            key(
                g,x+20,y+19,18,
                "S",mc.options.keyDown.isDown()
            );

            key(
                g,x+40,y+19,18,
                "D",mc.options.keyRight.isDown()
            );

            key(
                g,x,y+38,58,
                "SPACE",mc.options.keyJump.isDown()
            );
        }

        // Coordinates

        int bottom=h-24;

        if (enabled[32]) {
            String xyz=String.format(
                Locale.ROOT,
                "XYZ  %.0f  %.0f  %.0f",
                p.getX(),p.getY(),p.getZ()
            );

            label(g,xyz,7,bottom,fx(32,0));
            bottom-=20;
        }

        // Speed

        if (enabled[35]) {
            double bps=Math.hypot(
                p.getDeltaMovement().x,
                p.getDeltaMovement().z
            )*20;

            String value=String.format(
                Locale.ROOT,
                "%.2f BPS",
                bps
            );

            label(g,value,7,bottom,fx(35,0));
            bottom-=20;
        }

        // Clock

        if (enabled[36]) {
            label(
                g,
                LocalTime.now().format(CLOCK),
                7,7,fx(36,0)
            );
        }

        // Armor durability

        if (enabled[33]) {
            EquipmentSlot[] slots={
                EquipmentSlot.HEAD,
                EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,
                EquipmentSlot.FEET
            };

            String[] names={
                "Шлем",
                "Нагрудник",
                "Поножи",
                "Ботинки"
            };

            int line=0;

            for (int i=0;i<slots.length;i++) {
                var stack=p.getItemBySlot(slots[i]);

                if (stack.isEmpty()) continue;

                int max=stack.getMaxDamage();

                if (max<=0) continue;

                int percent=(int)(
                    100.0*(max-stack.getDamageValue())/max
                );

                String value=names[i]+" "+percent+"%";

                int bw=width(value)+14;

                label(
                    g,value,
                    w-bw-7,h-24-line*19,
                    percent<20
                        ? 0xFFFF6565
                        : fx(33,i*24)
                );

                line++;
            }
        }

        // Active potion effects

        if (enabled[34]) {
            int y=enabled[30]
                ? listBottom+5
                : 7;

            for (var effect:p.getActiveEffects()) {
                if (y>h-105) break;

                String name=effect.getEffect()
                    .value()
                    .getDisplayName()
                    .getString();

                int seconds=Math.max(
                    0,effect.getDuration()/20
                );

                String duration=String.format(
                    Locale.ROOT,
                    "%d:%02d",
                    seconds/60,
                    seconds%60
                );

                String value=
                    fit(name,98)+" "+duration;

                int bw=width(value)+14;

                label(
                    g,value,
                    w-bw-7,y,
                    fx(34,y)
                );

                y+=19;
            }
        }

        // Player health

        if (enabled[37]) {
            int x=cx-45;
            int y=h-69;

            panel(g,x,y,90,19);

            String value=String.format(
                Locale.ROOT,
                "%.1f / %.1f HP",
                p.getHealth(),
                p.getMaxHealth()
            );

            text(
                g,value,
                cx-width(value)/2,
                y+5,fx(37,0)
            );

            double ratio=p.getHealth()
                /Math.max(1.0f,p.getMaxHealth());

            rounded(
                g,x+7,y+15,
                (int)(76*Math.min(1,ratio)),
                2,1,fx(37,0)
            );
        }

        // Additional custom crosshair

        if (enabled[15] &&
            mc.options.getCameraType().isFirstPerson()) {

            int c=fx(15,0);

            int length=2+strength[15]/2;
            int gap=mode[15]==1 ? 4 : 2;

            if (mode[15]!=2) {
                g.fill(
                    cx-gap-length,cy,
                    cx-gap,cy+1,c
                );

                g.fill(
                    cx+gap+1,cy,
                    cx+gap+length+1,cy+1,c
                );

                g.fill(
                    cx,cy-gap-length,
                    cx+1,cy-gap,c
                );

                g.fill(
                    cx,cy+gap+1,
                    cx+1,cy+gap+length+1,c
                );
            } else {
                rounded(
                    g,cx-2,cy-2,
                    5,5,2,c
                );
            }
        }

        if (enabled[17]) {
            int size=1+strength[17]/5;

            g.fill(
                cx-size,cy-size,
                cx+size+1,cy+size+1,
                fx(17,0)
            );
        }

        // Target HUD

        var target=NovaClient.target;

        if (enabled[1] && target!=null &&
            now-NovaClient.targetTime<3500) {

            int boxWidth=124;
            int boxHeight=40;

            int x=mode[1]==1
                ? cx-boxWidth/2
                : cx+17;

            int y=mode[1]==1
                ? cy+35
                : cy+13;

            if (mode[1]==2) {
                x=7;
                y=h-110;
            }

            x=Math.max(
                4,Math.min(w-boxWidth-4,x)
            );

            y=Math.max(
                4,Math.min(h-boxHeight-4,y)
            );

            int c=fx(1,0);

            glow(g,x,y,boxWidth,boxHeight,c);
            panel(g,x,y,boxWidth,boxHeight);

            rounded(
                g,x+5,y+5,
                30,30,5,
                alpha(c,32)
            );

            logo(g,x+20,y+20,c);

            String name=fit(
                target.getName().getString(),
                79
            );

            text(
                g,name,
                x+40,y+6,
                0xFFFFFFFF
            );

            float hp=Math.max(
                0,target.getHealth()
            );

            float max=Math.max(
                1,target.getMaxHealth()
            );

            float ratio=Math.min(1,hp/max);

            if (previousTarget!=target.getId()) {
                previousTarget=target.getId();
                animatedHealth=ratio;
                lastFrame=now;
            }

            double dt=Math.max(
                0,Math.min(0.1,(now-lastFrame)/1000.0)
            );

            lastFrame=now;

            float smooth=(float)(
                1-Math.exp(-dt*9)
            );

            animatedHealth+=(
                ratio-animatedHealth
            )*smooth;

            if (!animations) {
                animatedHealth=ratio;
            }

            String health=String.format(
                Locale.ROOT,
                "%.1f HP",
                hp
            );

            text(
                g,health,
                x+40,y+17,c
            );

            rounded(
                g,x+40,y+29,
                77,5,2,
                0xFF33333F
            );

            rounded(
                g,x+40,y+29,
                (int)(77*animatedHealth),
                5,2,c
            );
        }

        // Notifications

        if (notifications &&
            !notice.isEmpty() &&
            now-noticeTime<1800) {

            int bw=width(notice)+18;

            panel(
                g,cx-bw/2,33,
                bw,19
            );

            text(
                g,notice,
                cx-width(notice)/2,
                39,ui(0)
            );
        }
    }
}
''')

# ============================================================
# COMPLETE RUSSIAN GUI
# ============================================================

java("NovaScreen", r'''
package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import static dev.nova.NovaConfig.*;
import static dev.nova.NovaRender.*;

public final class NovaScreen extends Screen {

    private int category=0;
    private int selected=-1;
    private int editor=-1;

    private int themeGroup=-1;

    private long opened=System.currentTimeMillis();
    private long lastFrame=opened;

    private final float[] toggles=new float[COUNT];
    private final float[] hover=new float[COUNT];

    private static final int W=314;
    private static final int H=226;

    private static final int WHITE=0xFFF4F4F8;
    private static final int MUTED=0xFF92929F;

    public NovaScreen() {
        super(Component.literal("NOVA Visuals"));

        for (int i=0;i<COUNT;i++) {
            toggles[i]=enabled[i] ? 1 : 0;
        }
    }

    private int left() {
        return width/2-W/2;
    }

    private int top() {
        double t=Math.min(
            1,
            (System.currentTimeMillis()-opened)/230.0
        );

        int offset=animations
            ? (int)(12*Math.pow(1-t,3))
            : 0;

        return height/2-H/2+offset;
    }

    private boolean inside(
        double mx,
        double my,
        int x,
        int y,
        int w,
        int h
    ) {
        return mx>=x && my>=y &&
            mx<x+w && my<y+h;
    }

    private int sliderValue(
        double mx,
        int x,
        int w,
        int min,
        int max
    ) {
        double t=Math.max(
            0,Math.min(1,(mx-x)/w)
        );

        return (int)Math.round(
            min+t*(max-min)
        );
    }

    private void button(
        GuiGraphics g,
        int x,
        int y,
        int w,
        String name,
        boolean active
    ) {
        int c=ui(0);

        rounded(
            g,x,y,w,18,5,
            active
                ? alpha(c,205)
                : 0xFF24242E
        );

        text(
            g,name,
            x+(w-NovaRender.width(name))/2,
            y+5,
            active ? contrast(c) : WHITE
        );
    }

    @Override
    public void render(
        GuiGraphics g,
        int mx,
        int my,
        float delta
    ) {
        long now=System.currentTimeMillis();

        double dt=Math.max(
            0,Math.min(0.1,(now-lastFrame)/1000.0)
        );

        lastFrame=now;

        float ease=animations
            ? (float)(1-Math.exp(-dt*16))
            : 1;

        int x=left();
        int y=top();

        int accent=ui(0);

        g.fill(0,0,width,height,0x8804070D);

        glow(g,x,y,W,H,accent);

        rounded(
            g,x-1,y-1,W+2,H+2,
            12,alpha(accent,95)
        );

        rounded(
            g,x,y,W,H,
            11,alpha(
                0x0B0B11,
                Math.min(255,opacity*2+52)
            )
        );

        rounded(
            g,x+4,y+4,87,H-8,
            8,0xBE111119
        );

        g.fill(
            x+93,y+14,
            x+94,y+H-14,
            0x30FFFFFF
        );

        // Branding

        glow(
            g,x+11,y+9,
            19,19,accent
        );

        rounded(
            g,x+11,y+9,
            19,19,5,
            alpha(accent,30)
        );

        logo(g,x+20,y+18,accent);

        text(g,"NOVA",x+35,y+10,WHITE);

        text(
            g,"REBIRTH",
            x+35,y+21,
            accent
        );

        // Categories

        for (int i=0;i<CATEGORIES.length;i++) {
            int bx=x+8;
            int by=y+36+i*19;

            boolean active=i==category;

            boolean over=inside(
                mx,my,bx,by,79,17
            );

            if (active) {
                rounded(
                    g,bx,by,79,17,
                    5,alpha(accent,32)
                );

                rounded(
                    g,bx,by+3,2,11,
                    1,accent
                );
            } else if (over) {
                rounded(
                    g,bx,by,79,17,
                    5,0x16FFFFFF
                );
            }

            text(
                g,CATEGORIES[i],
                bx+7,by+5,
                active ? accent :
                over ? WHITE : MUTED
            );
        }

        text(
            g,"v"+VERSION,
            x+15,y+211,
            0xFF777784
        );

        // Main area

        String title=CATEGORIES[category];

        if (selected>=0) title=NAMES[selected];
        if (editor>=0) title="Редактор цвета";

        text(
            g,title,
            x+103,y+13,WHITE
        );

        if (selected>=0 || editor>=0) {
            button(
                g,x+257,y+8,
                49,"Назад",false
            );
        } else {
            int count=0;

            for (boolean active:enabled) {
                if (active) count++;
            }

            String value=count+" / "+COUNT;

            text(
                g,value,
                x+304-NovaRender.width(value),
                y+13,accent
            );
        }

        g.fill(
            x+101,y+32,
            x+305,y+33,
            0x24FFFFFF
        );

        if (editor>=0) {
            drawEditor(g,x,y);
            return;
        }

        if (selected>=0) {
            drawFeature(g,x,y);
            return;
        }

        if (category==7) {
            drawThemes(g,x,y);
            return;
        }

        if (category==8) {
            drawSettings(g,x,y);
            return;
        }

        text(
            g,"ЛКМ: вкл/выкл   ПКМ: настройки",
            x+102,y+40,
            MUTED
        );

        int[] list=MODULES[category];

        for (int i=0;i<list.length;i++) {
            int id=list[i];

            int col=i%2;
            int row=i/2;

            int bx=x+100+col*104;
            int by=y+55+row*30;

            boolean over=inside(
                mx,my,bx,by,100,26
            );

            toggles[id]+=(
                (enabled[id] ? 1 : 0)-toggles[id]
            )*ease;

            hover[id]+=(
                (over ? 1 : 0)-hover[id]
            )*ease;

            int c=fx(id,0);

            if (enabled[id]) {
                rounded(
                    g,bx,by,100,26,
                    6,alpha(accent,38)
                );
            } else {
                rounded(
                    g,bx,by,100,26,
                    6,0xFF272730
                );
            }

            int shade=22+(int)(hover[id]*10);

            int bg=0xFF000000
                |(shade<<16)
                |(shade<<8)
                |(shade+8);

            rounded(
                g,bx+1,by+1,
                98,24,5,bg
            );

            text(
                g,
                fit(NAMES[id],89),
                bx+5,by+4,
                enabled[id] ? WHITE : 0xFFABABB7
            );

            rounded(
                g,bx+6,by+16,
                5,5,2,c
            );

            text(
                g,
                enabled[id] ? "Вкл" : "Выкл",
                bx+15,by+14,
                enabled[id] ? accent : MUTED
            );

            toggle(
                g,bx+75,by+13,
                toggles[id],accent
            );
        }

        text(
            g,"NOVA  /  Правый Shift",
            x+102,y+211,
            0xFF696977
        );
    }

    private String modeName(int id) {
        if (id==29) {
            return switch (mode[id]) {
                case 1 -> "Мини";
                case 2 -> "FPS";
                default -> "Полный";
            };
        }

        if (id==1) {
            return switch (mode[id]) {
                case 1 -> "По центру";
                case 2 -> "Слева";
                default -> "У прицела";
            };
        }

        if (id==15) {
            return switch (mode[id]) {
                case 1 -> "Широкий";
                case 2 -> "Точка";
                default -> "Крест";
            };
        }

        return switch (mode[id]) {
            case 1 -> "Мелкий";
            case 2 -> "Крупный";
            default -> "Обычный";
        };
    }

    private void drawFeature(
        GuiGraphics g,
        int x,
        int y
    ) {
        int id=selected;
        int c=fx(id,0);

        panel(g,x+100,y+42,205,164);

        text(g,"Состояние",x+110,y+53,WHITE);

        toggle(
            g,x+272,y+52,
            enabled[id] ? 1 : 0,
            ui(0)
        );

        text(
            g,"Интенсивность: "+strength[id],
            x+110,y+75,WHITE
        );

        bar(
            g,x+111,y+90,
            180,(strength[id]-1)/9.0,
            ui(0)
        );

        text(g,"Режим",x+110,y+107,MUTED);

        button(
            g,x+190,y+102,
            102,modeName(id),false
        );

        text(
            g,"Свой цвет",
            x+110,y+130,
            WHITE
        );

        toggle(
            g,x+272,y+128,
            custom[id] ? 1 : 0,
            ui(0)
        );

        rounded(
            g,x+110,y+149,
            181,19,5,c
        );

        String name="Изменить цвет";

        text(
            g,name,
            x+200-NovaRender.width(name)/2,
            y+155,contrast(c)
        );

        button(
            g,x+110,y+178,
            181,"Сбросить настройки",false
        );

        text(
            g,"Параметры зависят от функции",
            x+103,y+212,MUTED
        );
    }

    private void drawThemes(
        GuiGraphics g,
        int x,
        int y
    ) {
        text(
            g,"Независимые цвета",
            x+103,y+41,MUTED
        );

        for (int i=0;i<4;i++) {
            int by=y+54+i*27;

            panel(g,x+100,by,205,23);

            text(
                g,GROUPS[i],
                x+108,by+8,WHITE
            );

            int c=color(i,0);

            rounded(
                g,x+266,by+5,
                30,13,4,c
            );

            if (rainbow[i]) {
                text(
                    g,"RGB",
                    x+237,by+8,c
                );
            }
        }

        text(
            g,"Быстрые темы",
            x+103,y+166,MUTED
        );

        button(g,x+101,y+180,48,"Снег",false);
        button(g,x+152,y+180,48,"Лил.",false);
        button(g,x+203,y+180,48,"Лёд",false);
        button(g,x+254,y+180,48,"RGB",false);

        text(
            g,"Нажми на нужную группу",
            x+103,y+211,MUTED
        );
    }

    private void drawEditor(
        GuiGraphics g,
        int x,
        int y
    ) {
        int c=color(editor,0);

        rounded(
            g,x+102,y+42,
            201,25,6,c
        );

        String hex=String.format(
            "#%06X",
            colors[editor]&0xFFFFFF
        );

        text(
            g,hex,
            x+201-NovaRender.width(hex)/2,
            y+51,contrast(c)
        );

        String[] channelNames={"R","G","B"};

        int[] channelColors={
            0xFFFF626D,
            0xFF63FCA2,
            0xFF69A5FF
        };

        for (int i=0;i<3;i++) {
            int shift=(2-i)*8;

            int value=(colors[editor]>>shift)&255;

            int by=y+79+i*23;

            text(
                g,channelNames[i],
                x+104,by,channelColors[i]
            );

            bar(
                g,x+122,by+2,
                143,value/255.0,
                channelColors[i]
            );

            text(
                g,""+value,
                x+273,by,WHITE
            );
        }

        text(
            g,"Радуга",
            x+104,y+149,WHITE
        );

        toggle(
            g,x+278,y+147,
            rainbow[editor] ? 1 : 0,
            ui(0)
        );

        for (int i=0;i<PALETTE.length;i++) {
            int px=x+103+(i%6)*33;
            int py=y+165+(i/6)*19;

            rounded(
                g,px,py,29,15,4,
                0xFF000000|PALETTE[i]
            );
        }

        text(
            g,"Нажимай на шкалы RGB",
            x+103,y+211,MUTED
        );
    }

    private void drawSettings(
        GuiGraphics g,
        int x,
        int y
    ) {
        text(
            g,"Прозрачность: "+opacity+"%",
            x+104,y+42,WHITE
        );

        bar(
            g,x+105,y+55,190,
            (opacity-45)/55.0,ui(0)
        );

        text(
            g,"Скорость RGB: "+rgbSpeed,
            x+104,y+69,WHITE
        );

        bar(
            g,x+105,y+82,190,
            (rgbSpeed-1)/9.0,ui(0)
        );

        text(
            g,"Лимит частиц: "+budget,
            x+104,y+96,WHITE
        );

        bar(
            g,x+105,y+109,190,
            (budget-20)/180.0,ui(0)
        );

        text(
            g,"Плавные анимации",
            x+104,y+126,WHITE
        );

        toggle(
            g,x+275,y+124,
            animations ? 1 : 0,ui(0)
        );

        text(
            g,"Свечение и тени",
            x+104,y+145,WHITE
        );

        toggle(
            g,x+275,y+143,
            shadows ? 1 : 0,ui(0)
        );

        text(
            g,"Уведомления",
            x+104,y+164,WHITE
        );

        toggle(
            g,x+275,y+162,
            notifications ? 1 : 0,ui(0)
        );

        button(
            g,x+103,y+183,
            194,"Сбросить всё",false
        );

        text(
            g,"Настройки сохраняются сами",
            x+103,y+211,MUTED
        );
    }

    private void preset(int id) {
        for (int i=0;i<4;i++) {
            rainbow[i]=false;
        }

        if (id==0) {
            colors[0]=0xFFFFFF;
            colors[1]=0xFFFFFF;
            colors[2]=0xFFFFFF;
            colors[3]=0xFFFFFF;
        }

        if (id==1) {
            colors[0]=0xD5BDFF;
            colors[1]=0xAD84FF;
            colors[2]=0xE7DBFF;
            colors[3]=0xC6A3FF;
        }

        if (id==2) {
            colors[0]=0xD7F7FF;
            colors[1]=0x69DDFF;
            colors[2]=0xDCFAFF;
            colors[3]=0x9BEAFF;
        }

        if (id==3) {
            for (int i=0;i<4;i++) {
                rainbow[i]=true;
            }
        }
    }

    private void back() {
        if (editor>=0) {
            editor=-1;
        } else if (selected>=0) {
            selected=-1;
        }
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {
        double mx=event.x();
        double my=event.y();

        int mb=event.button();

        int x=left();
        int y=top();

        for (int i=0;i<CATEGORIES.length;i++) {
            if (inside(
                mx,my,
                x+8,y+36+i*19,
                79,17
            )) {
                category=i;
                selected=-1;
                editor=-1;
                themeGroup=-1;
                return true;
            }
        }

        if ((editor>=0 || selected>=0) &&
            inside(mx,my,x+257,y+8,49,18)) {

            back();
            NovaConfig.save();
            return true;
        }

        if (editor>=0) {
            for (int i=0;i<3;i++) {
                int by=y+79+i*23;

                if (inside(
                    mx,my,x+118,by-4,152,14
                )) {
                    int value=sliderValue(
                        mx,x+122,143,0,255
                    );

                    int shift=(2-i)*8;

                    colors[editor]=(
                        colors[editor]&~(255<<shift)
                    )|(value<<shift);

                    rainbow[editor]=false;

                    NovaConfig.save();
                    return true;
                }
            }

            if (inside(mx,my,x+102,y+143,199,18)) {
                rainbow[editor]=!rainbow[editor];
                NovaConfig.save();
                return true;
            }

            for (int i=0;i<PALETTE.length;i++) {
                int px=x+103+(i%6)*33;
                int py=y+165+(i/6)*19;

                if (inside(mx,my,px,py,29,15)) {
                    colors[editor]=PALETTE[i];
                    rainbow[editor]=false;

                    NovaConfig.save();
                    return true;
                }
            }

            return true;
        }

        if (selected>=0) {
            int id=selected;

            if (inside(mx,my,x+106,y+47,190,20)) {
                enabled[id]=!enabled[id];
            }

            if (inside(mx,my,x+107,y+84,188,15)) {
                strength[id]=sliderValue(
                    mx,x+111,180,1,10
                );
            }

            if (inside(mx,my,x+190,y+102,102,18)) {
                mode[id]=(mode[id]+1)%3;
            }

            if (inside(mx,my,x+107,y+124,190,19)) {
                custom[id]=!custom[id];

                if (custom[id]) {
                    colors[id+4]=colors[group(id)];
                }
            }

            if (inside(mx,my,x+110,y+149,181,19)) {
                if (!custom[id]) {
                    colors[id+4]=colors[group(id)];
                    rainbow[id+4]=rainbow[group(id)];
                }

                custom[id]=true;
                editor=id+4;
            }

            if (inside(mx,my,x+110,y+178,181,18)) {
                custom[id]=false;
                mode[id]=0;
                strength[id]=5;
                rainbow[id+4]=false;
                colors[id+4]=colors[group(id)];
            }

            NovaConfig.save();
            return true;
        }

        if (category==7) {
            for (int i=0;i<4;i++) {
                if (inside(
                    mx,my,
                    x+100,y+54+i*27,
                    205,23
                )) {
                    editor=i;
                    themeGroup=i;
                    return true;
                }
            }

            for (int i=0;i<4;i++) {
                if (inside(
                    mx,my,
                    x+101+i*51,y+180,
                    48,18
                )) {
                    preset(i);
                    NovaConfig.save();
                    return true;
                }
            }

            return true;
        }

        if (category==8) {
            if (inside(mx,my,x+101,y+50,198,15)) {
                opacity=sliderValue(
                    mx,x+105,190,45,100
                );
            }

            if (inside(mx,my,x+101,y+77,198,15)) {
                rgbSpeed=sliderValue(
                    mx,x+105,190,1,10
                );
            }

            if (inside(mx,my,x+101,y+104,198,15)) {
                budget=sliderValue(
                    mx,x+105,190,20,200
                );
            }

            if (inside(mx,my,x+103,y+119,195,18)) {
                animations=!animations;
            }

            if (inside(mx,my,x+103,y+138,195,18)) {
                shadows=!shadows;
            }

            if (inside(mx,my,x+103,y+157,195,18)) {
                notifications=!notifications;
            }

            if (inside(mx,my,x+103,y+183,194,18)) {
                NovaConfig.defaults();

                for (int i=0;i<COUNT;i++) {
                    toggles[i]=enabled[i] ? 1 : 0;
                }
            }

            NovaConfig.save();
            return true;
        }

        int[] list=MODULES[category];

        for (int i=0;i<list.length;i++) {
            int id=list[i];

            int bx=x+100+(i%2)*104;
            int by=y+55+(i/2)*30;

            if (inside(mx,my,bx,by,100,26)) {
                if (mb==1) {
                    selected=id;
                } else if (mb==0) {
                    enabled[id]=!enabled[id];

                    NovaHud.notify(
                        NAMES[id]+(
                            enabled[id]
                                ? " включено"
                                : " выключено"
                        )
                    );
                }

                NovaConfig.save();
                return true;
            }
        }

        return true;
    }

    @Override
    public void onClose() {
        NovaConfig.save();
        super.onClose();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
''')

# ============================================================
# GENERATOR VALIDATION
# ============================================================

required = [
    "settings.gradle",
    "build.gradle",
    "gradle.properties",
    "src/main/resources/fabric.mod.json",
    "src/main/resources/assets/novavisuals/icon.png",
    "src/main/java/dev/nova/NovaConfig.java",
    "src/main/java/dev/nova/NovaRender.java",
    "src/main/java/dev/nova/NovaClient.java",
    "src/main/java/dev/nova/NovaEffects.java",
    "src/main/java/dev/nova/NovaHud.java",
    "src/main/java/dev/nova/NovaScreen.java",
]

for filename in required:
    file = root / filename

    if not file.exists():
        raise RuntimeError("Missing file: " + filename)

    if file.stat().st_size == 0:
        raise RuntimeError("Empty file: " + filename)

for file in root.rglob("*.java"):
    source = file.read_text(encoding="utf-8")

    if source.count("{") != source.count("}"):
        raise RuntimeError(
            "Unbalanced Java braces: " + str(file)
        )

    print(
        "[NOVA] Generated:",
        file.name,
        "-",
        len(source.splitlines()),
        "lines"
    )

print("============================================")
print("NOVA VISUALS 0.6.0 REBIRTH")
print("Minecraft 1.21.11 Fabric")
print("Project generation complete")
print("Ready for Gradle compilation")
print("============================================")


# ============================================================
# NOVA VISUALS 0.7.0 LUMINA
# Custom world geometry renderer
# Requires NOVA 0.6.0 REBIRTH
# ============================================================

from pathlib import Path
import json
import struct
import zlib

print("[NOVA] Installing LUMINA rendering engine...")

lumina_root = Path("NOVA-Visuals")
lumina_java = lumina_root / "src/main/java/dev/nova"


def lumina_read(name):
    return (lumina_java / name).read_text(encoding="utf-8")


def lumina_save(name, source):
    (lumina_java / name).write_text(
        source.strip() + "\n",
        encoding="utf-8"
    )


def lumina_replace(source, old, new, label):
    if old not in source:
        raise RuntimeError(
            "[LUMINA] Missing source marker: " + label
        )

    return source.replace(old, new, 1)


def lumina_section(source, start, end, replacement):
    a = source.index(start)
    b = source.index(end, a)

    return source[:a] + replacement + source[b:]


# ============================================================
# GENERATED WHITE TEXTURE
# ============================================================

def lumina_chunk(name, data):
    return (
        struct.pack(">I", len(data))
        + name
        + data
        + struct.pack(
            ">I",
            zlib.crc32(name + data) & 0xffffffff
        )
    )


def lumina_white_texture():
    size = 16

    raw = bytearray()

    for y in range(size):
        raw.append(0)

        for x in range(size):
            raw.extend((255, 255, 255, 255))

    header = struct.pack(
        ">IIBBBBB",
        size, size,
        8, 6, 0, 0, 0
    )

    png = (
        b"\x89PNG\r\n\x1a\n"
        + lumina_chunk(b"IHDR", header)
        + lumina_chunk(
            b"IDAT",
            zlib.compress(bytes(raw), 9)
        )
        + lumina_chunk(b"IEND", b"")
    )

    path = (
        lumina_root
        / "src/main/resources/assets/novavisuals"
        / "textures/effect/white.png"
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


lumina_white_texture()

# ============================================================
# UPDATE MOD VERSION
# ============================================================

lumina_metadata_path = (
    lumina_root
    / "src/main/resources/fabric.mod.json"
)

lumina_metadata = json.loads(
    lumina_metadata_path.read_text(encoding="utf-8")
)

lumina_metadata["version"] = "0.7.0"
lumina_metadata["description"] = (
    "LUMINA - Custom world visual effects"
)

lumina_metadata_path.write_text(
    json.dumps(
        lumina_metadata,
        ensure_ascii=False,
        indent=4
    ),
    encoding="utf-8"
)

# ============================================================
# UPDATE CONFIG
# ============================================================

config = lumina_read("NovaConfig.java")

config = config.replace(
    'VERSION = "0.6.0"',
    'VERSION = "0.7.0"'
)

config = config.replace(
    '"Круги прыжка"',
    '"Круги прыжка"'
)

config = config.replace(
    '"След движения"',
    '"Световой след"'
)

config = config.replace(
    '"Приземление"',
    '"Волна посадки"'
)

config = config.replace(
    '"Нимб"',
    '"Нимб"'
)

config = config.replace(
    '"Крылья"',
    '"3D Крылья"'
)

lumina_save("NovaConfig.java", config)

# ============================================================
# REMOVE OLD DUST-BASED EFFECTS
# ============================================================

effects = lumina_read("NovaEffects.java")

effects = lumina_section(
    effects,
    "public static void wave(",
    "public static void ring(",
    r'''
public static void wave(
    int id,
    double x,
    double y,
    double z
) {
    NovaWorldRenderer.addWave(id,x,y,z);
}

'''
)

effects = lumina_section(
    effects,
    "var iterator=waves.iterator();",
    "if (!positionReady)",
    r'''
// LUMINA: jump waves are now rendered
// as continuous world geometry.

'''
)

effects = lumina_section(
    effects,
    "// Movement trail",
    "// Sprint particles",
    r'''
// LUMINA: continuous ribbon renderer
NovaWorldRenderer.recordPosition(x,y,z);

'''
)

effects = lumina_section(
    effects,
    "// Halo",
    "// Crown",
    r'''
// LUMINA: halo and wings are rendered
// by NovaWorldRenderer instead of dust.

'''
)

effects = lumina_replace(
    effects,
    "waves.clear();",
    "waves.clear();\n        NovaWorldRenderer.clear();",
    "world renderer cleanup"
)

lumina_save("NovaEffects.java", effects)

# ============================================================
# REGISTER NEW RENDERER
# ============================================================

client = lumina_read("NovaClient.java")

client = lumina_replace(
    client,
    "NovaConfig.load();",
    r'''NovaConfig.load();

        NovaWorldRenderer.initialize();''',
    "client initialization"
)

client = client.replace(
    "REBIRTH 0.6.0",
    "LUMINA 0.7.0"
)

lumina_save("NovaClient.java", client)

# ============================================================
# NEW WORLD RENDERER
# ============================================================

lumina_save("NovaWorldRenderer.java", r'''
package dev.nova;

import java.util.ArrayList;
import java.util.ArrayDeque;

import org.joml.Matrix4f;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.world.phys.Vec3;

import net.fabricmc.fabric.api.client.rendering.v1.world.WorldRenderEvents;

import static dev.nova.NovaConfig.*;

public final class NovaWorldRenderer {

    private static final double TAU = Math.PI * 2.0;

    private static final int SEGMENTS = 96;

    private static final int FULL_BRIGHT = 15728880;

    private static final Identifier WHITE =
        Identifier.fromNamespaceAndPath(
            "novavisuals",
            "textures/effect/white.png"
        );

    private static final double[] COS =
        new double[SEGMENTS + 1];

    private static final double[] SIN =
        new double[SEGMENTS + 1];

    private static final ArrayList<Wave> WAVES =
        new ArrayList<>();

    private static final ArrayDeque<TrailPoint> TRAIL =
        new ArrayDeque<>();

    private static boolean initialized;

    private static final class Wave {

        final int id;

        final double x;
        final double y;
        final double z;

        final long started;

        Wave(
            int id,
            double x,
            double y,
            double z
        ) {
            this.id = id;

            this.x = x;
            this.y = y;
            this.z = z;

            this.started =
                System.nanoTime();
        }
    }

    private record TrailPoint(
        double x,
        double y,
        double z,
        long time
    ) {}

    static {
        for (int i=0;i<=SEGMENTS;i++) {
            double a = TAU*i/SEGMENTS;

            COS[i] = Math.cos(a);
            SIN[i] = Math.sin(a);
        }
    }

    public static void clear() {
        WAVES.clear();
        TRAIL.clear();
    }

    public static void addWave(
        int id,
        double x,
        double y,
        double z
    ) {
        if (!enabled[id]) return;

        while (WAVES.size()>=8) {
            WAVES.remove(0);
        }

        WAVES.add(
            new Wave(id,x,y,z)
        );
    }

    public static void recordPosition(
        double x,
        double y,
        double z
    ) {
        if (!enabled[6]) {
            TRAIL.clear();
            return;
        }

        long now = System.nanoTime();

        while (!TRAIL.isEmpty() &&
            now-TRAIL.getFirst().time()>1200000000L) {

            TRAIL.removeFirst();
        }

        if (!TRAIL.isEmpty()) {
            TrailPoint last = TRAIL.getLast();

            double dx = x-last.x();
            double dy = y-last.y();
            double dz = z-last.z();

            double distance =
                dx*dx+dy*dy+dz*dz;

            if (distance>16) {
                TRAIL.clear();
            } else if (distance<0.0016) {
                return;
            }
        }

        TRAIL.addLast(
            new TrailPoint(x,y,z,now)
        );

        while (TRAIL.size()>32) {
            TRAIL.removeFirst();
        }
    }

    public static void initialize() {
        if (initialized) return;

        initialized=true;

        WorldRenderEvents.AFTER_ENTITIES.register(
            context -> {
                Minecraft mc =
                    Minecraft.getInstance();

                if (mc.player==null ||
                    mc.level==null) return;

                PoseStack poses =
                    context.matrices();

                var consumers =
                    context.consumers();

                if (poses==null ||
                    consumers==null) return;

                Vec3 camera =
                    mc.gameRenderer
                        .getMainCamera()
                        .position();

                poses.pushPose();

                try {
                    poses.translate(
                        -camera.x,
                        -camera.y,
                        -camera.z
                    );

                    VertexConsumer buffer =
                        consumers.getBuffer(
                            RenderTypes.entityTranslucent(
                                WHITE
                            )
                        );

                    Matrix4f matrix =
                        poses.last().pose();

                    long now = System.nanoTime();

                    drawWaves(
                        matrix,
                        buffer,
                        now
                    );

                    if (enabled[6]) {
                        drawTrail(
                            matrix,
                            buffer,
                            now
                        );
                    }

                    if (!mc.options
                        .getCameraType()
                        .isFirstPerson()) {

                        double x =
                            mc.player.getX();

                        double y =
                            mc.player.getY();

                        double z =
                            mc.player.getZ();

                        double yaw =
                            Math.toRadians(
                                mc.player.getYRot()
                            );

                        double time =
                            now/1000000000.0;

                        if (enabled[23]) {
                            drawHalo(
                                matrix,
                                buffer,
                                x,y,z,
                                time
                            );
                        }

                        if (enabled[24]) {
                            drawWings(
                                matrix,
                                buffer,
                                x,y,z,
                                yaw,
                                time
                            );
                        }
                    }
                } finally {
                    poses.popPose();
                }
            }
        );

        System.out.println(
            "[NOVA] LUMINA renderer registered"
        );
    }

    // ========================================================
    // VERTEX ENGINE
    // ========================================================

    private static void vertex(
        Matrix4f matrix,
        VertexConsumer buffer,
        double x,
        double y,
        double z,
        int color,
        int opacity,
        float u,
        float v
    ) {
        int r = (color>>16)&255;
        int g = (color>>8)&255;
        int b = color&255;

        int a = Math.max(
            0,
            Math.min(255,opacity)
        );

        buffer.addVertex(
            matrix,
            (float)x,
            (float)y,
            (float)z
        )
        .setColor(r,g,b,a)
        .setUv(u,v)
        .setOverlay(
            OverlayTexture.NO_OVERLAY
        )
        .setLight(FULL_BRIGHT)
        .setNormal(0.0f,1.0f,0.0f);
    }

    private static void quad(
        Matrix4f matrix,
        VertexConsumer buffer,
        Vec3 a,
        Vec3 b,
        Vec3 c,
        Vec3 d,
        int colorA,
        int colorB,
        int alphaA,
        int alphaB
    ) {
        vertex(
            matrix,buffer,
            a.x,a.y,a.z,
            colorA,alphaA,
            0,0
        );

        vertex(
            matrix,buffer,
            b.x,b.y,b.z,
            colorA,alphaA,
            1,0
        );

        vertex(
            matrix,buffer,
            c.x,c.y,c.z,
            colorB,alphaB,
            1,1
        );

        vertex(
            matrix,buffer,
            d.x,d.y,d.z,
            colorB,alphaB,
            0,1
        );
    }

    // ========================================================
    // CIRCULAR GRADIENT GEOMETRY
    // ========================================================

    private static void band(
        Matrix4f matrix,
        VertexConsumer buffer,
        int id,
        double x,
        double y,
        double z,
        double inner,
        double outer,
        double innerHeight,
        double outerHeight,
        int innerAlpha,
        int outerAlpha
    ) {
        if (outer<=0 || outer<=inner) {
            return;
        }

        inner = Math.max(0.001,inner);

        for (int i=0;i<SEGMENTS;i++) {
            int next = i+1;

            int colorA =
                fx(id,i*360/SEGMENTS);

            int colorB =
                fx(id,next*360/SEGMENTS);

            double ix0 =
                x+COS[i]*inner;

            double iz0 =
                z+SIN[i]*inner;

            double ix1 =
                x+COS[next]*inner;

            double iz1 =
                z+SIN[next]*inner;

            double ox0 =
                x+COS[i]*outer;

            double oz0 =
                z+SIN[i]*outer;

            double ox1 =
                x+COS[next]*outer;

            double oz1 =
                z+SIN[next]*outer;

            vertex(
                matrix,buffer,
                ix0,y+innerHeight,iz0,
                colorA,innerAlpha,
                0,0
            );

            vertex(
                matrix,buffer,
                ix1,y+innerHeight,iz1,
                colorB,innerAlpha,
                1,0
            );

            vertex(
                matrix,buffer,
                ox1,y+outerHeight,oz1,
                colorB,outerAlpha,
                1,1
            );

            vertex(
                matrix,buffer,
                ox0,y+outerHeight,oz0,
                colorA,outerAlpha,
                0,1
            );
        }
    }

    // ========================================================
    // GLASS WAVE
    // ========================================================

    private static void glassRing(
        Matrix4f matrix,
        VertexConsumer buffer,
        int id,
        double x,
        double y,
        double z,
        double radius,
        double power
    ) {
        double thickness =
            Math.min(
                radius*0.6,
                0.12+strength[id]*0.022
            );

        int glow =
            (int)(power*100);

        int core =
            (int)(power*175);

        int soft =
            (int)(power*48);

        band(
            matrix,buffer,id,
            x,y,z,
            radius-thickness,
            radius-thickness*0.45,
            0.0,0.025,
            0,soft
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius-thickness*0.45,
            radius-thickness*0.14,
            0.025,0.045,
            soft,glow
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius-thickness*0.14,
            radius,
            0.045,0.055,
            glow,core
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius,
            radius+thickness*0.25,
            0.055,0.025,
            core,soft
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius+thickness*0.25,
            radius+thickness*0.6,
            0.025,0.0,
            soft,0
        );
    }

    // ========================================================
    // NEON RING
    // ========================================================

    private static void neonRing(
        Matrix4f matrix,
        VertexConsumer buffer,
        int id,
        double x,
        double y,
        double z,
        double radius,
        double power
    ) {
        int center =
            (int)(245*power);

        int glow =
            (int)(85*power);

        double width =
            0.025+strength[id]*0.003;

        band(
            matrix,buffer,id,
            x,y,z,
            radius-width*5,
            radius-width,
            0,0.008,
            0,glow
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius-width,
            radius,
            0.008,0.015,
            glow,center
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius,
            radius+width,
            0.015,0.008,
            center,glow
        );

        band(
            matrix,buffer,id,
            x,y,z,
            radius+width,
            radius+width*5,
            0.008,0,
            glow,0
        );
    }

    // ========================================================
    // JUMP CIRCLES AND LANDING
    // ========================================================

    private static void drawWaves(
        Matrix4f matrix,
        VertexConsumer buffer,
        long now
    ) {
        var iterator =
            WAVES.iterator();

        while (iterator.hasNext()) {
            Wave wave =
                iterator.next();

            int id = wave.id;

            if (!enabled[id]) {
                iterator.remove();
                continue;
            }

            double duration =
                id==7 ? 0.85 : 1.15;

            double age =
                (now-wave.started)
                /1000000000.0;

            double progress =
                age/duration;

            if (progress>=1.0) {
                iterator.remove();
                continue;
            }

            progress =
                Math.max(0,progress);

            double eased =
                1-Math.pow(
                    1-progress,
                    2.35
                );

            double radius =
                0.12+eased*(
                    0.85+strength[id]*0.21
                );

            double fade =
                Math.pow(
                    1-progress,
                    0.85
                );

            double appear =
                Math.min(1,progress*12);

            double power =
                fade*appear;

            double y =
                wave.y+0.035;

            if (id==7) {
                radius*=0.8;
                power*=0.85;
            }

            if (mode[id]==0) {
                glassRing(
                    matrix,buffer,id,
                    wave.x,y,wave.z,
                    radius,power
                );
            }

            if (mode[id]==1) {
                neonRing(
                    matrix,buffer,id,
                    wave.x,y,wave.z,
                    radius,power
                );
            }

            if (mode[id]==2) {
                glassRing(
                    matrix,buffer,id,
                    wave.x,y,wave.z,
                    radius,power
                );

                glassRing(
                    matrix,buffer,id,
                    wave.x,y+0.005,wave.z,
                    radius*0.56,
                    power*0.85
                );
            }
        }
    }

    // ========================================================
    // CONTINUOUS TRAIL
    // ========================================================

    private static void drawTrail(
        Matrix4f matrix,
        VertexConsumer buffer,
        long now
    ) {
        if (TRAIL.size()<2) return;

        double lifetime =
            0.35+strength[6]*0.075;

        TrailPoint previous=null;

        int index=0;

        for (TrailPoint point:TRAIL) {
            if (previous==null) {
                previous=point;
                continue;
            }

            double ageA =
                (now-previous.time())
                /1000000000.0;

            double ageB =
                (now-point.time())
                /1000000000.0;

            double fadeA =
                Math.max(
                    0,1-ageA/lifetime
                );

            double fadeB =
                Math.max(
                    0,1-ageB/lifetime
                );

            if (fadeA<=0 && fadeB<=0) {
                previous=point;
                continue;
            }

            double dx =
                point.x()-previous.x();

            double dz =
                point.z()-previous.z();

            double length =
                Math.sqrt(dx*dx+dz*dz);

            if (length<0.0001 ||
                length>2.5) {

                previous=point;
                continue;
            }

            double width =
                0.055+strength[6]*0.016;

            if (mode[6]==1) {
                width*=0.55;
            }

            if (mode[6]==2) {
                width*=1.6;
            }

            double nx =
                -dz/length;

            double nz =
                dx/length;

            double wa =
                width*fadeA;

            double wb =
                width*fadeB;

            double ya =
                previous.y()+0.075;

            double yb =
                point.y()+0.075;

            int colorA =
                fx(6,index*11);

            int colorB =
                fx(6,index*11+12);

            int alphaA =
                (int)(185*fadeA);

            int alphaB =
                (int)(185*fadeB);

            vertex(
                matrix,buffer,
                previous.x()+nx*wa,
                ya,
                previous.z()+nz*wa,
                colorA,0,
                0,0
            );

            vertex(
                matrix,buffer,
                previous.x(),
                ya+0.018,
                previous.z(),
                colorA,alphaA,
                1,0
            );

            vertex(
                matrix,buffer,
                point.x(),
                yb+0.018,
                point.z(),
                colorB,alphaB,
                1,1
            );

            vertex(
                matrix,buffer,
                point.x()+nx*wb,
                yb,
                point.z()+nz*wb,
                colorB,0,
                0,1
            );

            vertex(
                matrix,buffer,
                previous.x(),
                ya+0.018,
                previous.z(),
                colorA,alphaA,
                0,0
            );

            vertex(
                matrix,buffer,
                previous.x()-nx*wa,
                ya,
                previous.z()-nz*wa,
                colorA,0,
                1,0
            );

            vertex(
                matrix,buffer,
                point.x()-nx*wb,
                yb,
                point.z()-nz*wb,
                colorB,0,
                1,1
            );

            vertex(
                matrix,buffer,
                point.x(),
                yb+0.018,
                point.z(),
                colorB,alphaB,
                0,1
            );

            index++;
            previous=point;
        }
    }

    // ========================================================
    // HALO
    // ========================================================

    private static void drawHalo(
        Matrix4f matrix,
        VertexConsumer buffer,
        double x,
        double y,
        double z,
        double time
    ) {
        double floatOffset =
            animations
                ? Math.sin(time*2.2)*0.035
                : 0;

        double height =
            y+2.12+floatOffset;

        double radius =
            0.22+strength[23]*0.025;

        if (mode[23]==0) {
            neonRing(
                matrix,buffer,23,
                x,height,z,
                radius,1.0
            );
        }

        if (mode[23]==1) {
            glassRing(
                matrix,buffer,23,
                x,height,z,
                radius,0.95
            );
        }

        if (mode[23]==2) {
            neonRing(
                matrix,buffer,23,
                x,height,z,
                radius,1.0
            );

            neonRing(
                matrix,buffer,23,
                x,height+0.07,z,
                radius*0.78,0.65
            );
        }
    }

    // ========================================================
    // ORIGINAL SEGMENTED WINGS
    // ========================================================

    private static Vec3 wingPoint(
        double x,
        double y,
        double z,
        double yaw,
        double side,
        double horizontal,
        double height,
        double depth
    ) {
        double sx =
            Math.cos(yaw);

        double sz =
            Math.sin(yaw);

        double bx =
            Math.sin(yaw);

        double bz =
            -Math.cos(yaw);

        return new Vec3(
            x+sx*horizontal*side+bx*depth,
            y+height,
            z+sz*horizontal*side+bz*depth
        );
    }

    private static void drawWings(
        Matrix4f matrix,
        VertexConsumer buffer,
        double x,
        double y,
        double z,
        double yaw,
        double time
    ) {
        double scale =
            0.65+strength[24]*0.085;

        double flap =
            animations
                ? Math.sin(time*3.6)*0.22
                : 0;

        int segments =
            mode[24]==1 ? 5 :
            mode[24]==2 ? 10 : 7;

        for (
            int side=-1;
            side<=1;
            side+=2
        ) {
            for (
                int i=0;
                i<segments;
                i++
            ) {
                double t =
                    i/(double)segments;

                double n =
                    (i+1)/(double)segments;

                double spanA =
                    (0.18+t*0.78)*scale;

                double spanB =
                    (0.18+n*0.78)*scale;

                double heightA =
                    1.46+Math.sin(t*Math.PI)*0.46
                    -t*0.28;

                double heightB =
                    1.46+Math.sin(n*Math.PI)*0.46
                    -n*0.28;

                double featherLength =
                    (0.34+Math.sin(
                        t*Math.PI
                    )*0.34)*scale;

                if (mode[24]==1) {
                    featherLength*=0.8;
                }

                if (mode[24]==2) {
                    featherLength*=1.15;
                }

                double depthA =
                    0.22+t*(0.42+flap);

                double depthB =
                    0.22+n*(0.42+flap);

                Vec3 a =
                    wingPoint(
                        x,y,z,yaw,side,
                        spanA,
                        heightA,
                        depthA
                    );

                Vec3 b =
                    wingPoint(
                        x,y,z,yaw,side,
                        spanB,
                        heightB,
                        depthB
                    );

                Vec3 c =
                    wingPoint(
                        x,y,z,yaw,side,
                        spanB+0.17*scale,
                        heightB-featherLength,
                        depthB+0.18
                    );

                Vec3 d =
                    wingPoint(
                        x,y,z,yaw,side,
                        spanA+0.13*scale,
                        heightA-featherLength*0.73,
                        depthA+0.12
                    );

                int mainColor =
                    fx(24,i*17);

                int lightColor =
                    brighten(
                        mainColor,
                        0.38
                    );

                int darkColor =
                    darken(
                        mainColor,
                        0.45
                    );

                quad(
                    matrix,buffer,
                    a,b,c,d,
                    lightColor,
                    mainColor,
                    230,155
                );

                Vec3 offset =
                    new Vec3(
                        Math.sin(yaw)*0.045,
                        -0.025,
                        -Math.cos(yaw)*0.045
                    );

                Vec3 a2 =
                    a.add(offset);

                Vec3 b2 =
                    b.add(offset);

                Vec3 c2 =
                    c.add(offset);

                Vec3 d2 =
                    d.add(offset);

                quad(
                    matrix,buffer,
                    d2,c2,b2,a2,
                    darkColor,
                    mainColor,
                    145,200
                );

                quad(
                    matrix,buffer,
                    a,a2,b2,b,
                    lightColor,
                    mainColor,
                    225,215
                );

                quad(
                    matrix,buffer,
                    b,b2,c2,c,
                    mainColor,
                    darkColor,
                    190,150
                );

                quad(
                    matrix,buffer,
                    c,c2,d2,d,
                    darkColor,
                    mainColor,
                    125,155
                );

                quad(
                    matrix,buffer,
                    d,d2,a2,a,
                    darkColor,
                    lightColor,
                    160,205
                );
            }
        }
    }

    private static int brighten(
        int c,
        double amount
    ) {
        int r=(c>>16)&255;
        int g=(c>>8)&255;
        int b=c&255;

        r+=(int)((255-r)*amount);
        g+=(int)((255-g)*amount);
        b+=(int)((255-b)*amount);

        return 0xFF000000
            |(r<<16)
            |(g<<8)
            |b;
    }

    private static int darken(
        int c,
        double amount
    ) {
        int r=(int)(
            ((c>>16)&255)*(1-amount)
        );

        int g=(int)(
            ((c>>8)&255)*(1-amount)
        );

        int b=(int)(
            (c&255)*(1-amount)
        );

        return 0xFF000000
            |(r<<16)
            |(g<<8)
            |b;
    }
}
''')

# ============================================================
# UPDATE RUSSIAN MENU
# ============================================================

screen = lumina_read("NovaScreen.java")

screen = screen.replace(
    '"REBIRTH"',
    '"LUMINA"'
)

screen = lumina_replace(
    screen,
    "private String modeName(int id) {",
    r'''
private String modeName(int id) {

        if (id==5 || id==7) {
            return switch (mode[id]) {
                case 1 -> "Неон";
                case 2 -> "Двойной";
                default -> "Стекло";
            };
        }

        if (id==6) {
            return switch (mode[id]) {
                case 1 -> "Тонкий";
                case 2 -> "Широкий";
                default -> "Лента";
            };
        }

        if (id==23) {
            return switch (mode[id]) {
                case 1 -> "Стекло";
                case 2 -> "Двойной";
                default -> "Неон";
            };
        }

        if (id==24) {
            return switch (mode[id]) {
                case 1 -> "Компактные";
                case 2 -> "Большие";
                default -> "Кристалл";
            };
        }

''',
    "new visual modes"
)

screen = lumina_replace(
    screen,
    '"Интенсивность: "+strength[id]',
    r'''(
                id==5 || id==7
                    ? "Радиус: "
                    : id==6
                    ? "Длина следа: "
                    : id==23 || id==24
                    ? "Размер: "
                    : "Интенсивность: "
            )+strength[id]''',
    "individual parameter labels"
)

screen = screen.replace(
    '"NOVA  /  Правый Shift"',
    '"LUMINA  /  Правый Shift"'
)

lumina_save("NovaScreen.java", screen)

# ============================================================
# VALIDATION
# ============================================================

lumina_required = [
    "NovaClient.java",
    "NovaConfig.java",
    "NovaRender.java",
    "NovaEffects.java",
    "NovaHud.java",
    "NovaScreen.java",
    "NovaWorldRenderer.java"
]

for name in lumina_required:
    source = lumina_read(name)

    if not source.strip():
        raise RuntimeError(
            "Empty file: " + name
        )

    if source.count("{") != source.count("}"):
        raise RuntimeError(
            "Unbalanced braces: " + name
        )

    print(
        "[LUMINA]",
        name,
        len(source.splitlines()),
        "lines"
    )

print("==========================================")
print("NOVA VISUALS 0.7.0 LUMINA")
print("Custom world geometry generated")
print("Glass / Neon / Double wave modes")
print("Continuous trail geometry")
print("Segmented wing geometry")
print("Halo geometry")
print("Ready for Gradle compilation")
print("==========================================")


# ============================================================
# NOVA VISUALS 0.8.0 CELESTIAL
# Requires NOVA 0.7.0 LUMINA
# ============================================================

from pathlib import Path
import json

print("[CELESTIAL] Installing NOVA Visuals 0.8.0")

croot = Path("NOVA-Visuals")
cjava = croot / "src/main/java/dev/nova"


def cel_read(name):
    return (cjava / name).read_text(encoding="utf-8")


def cel_save(name, source):
    (cjava / name).write_text(
        source.strip() + "\n",
        encoding="utf-8"
    )


def cel_replace(source, old, new, label):
    if old not in source:
        raise RuntimeError(
            "[CELESTIAL] Missing marker: " + label
        )

    return source.replace(old, new, 1)


def cel_section(source, start, end, replacement):
    a = source.index(start)
    b = source.index(end, a + len(start))

    return source[:a] + replacement + source[b:]


def cel_append(source, extra):
    pos = source.rfind("}")

    if pos < 0:
        raise RuntimeError("Missing Java class closing brace")

    return source[:pos] + "\n" + extra + "\n}\n"


# ============================================================
# VERSION
# ============================================================

meta_file = croot / "src/main/resources/fabric.mod.json"

meta = json.loads(
    meta_file.read_text(encoding="utf-8")
)

meta["version"] = "0.8.0"
meta["description"] = (
    "CELESTIAL - Custom 3D cosmetics and visual interface"
)

meta_file.write_text(
    json.dumps(
        meta,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

config = cel_read("NovaConfig.java")

config = config.replace(
    'VERSION = "0.7.0"',
    'VERSION = "0.8.0"'
)

config = config.replace(
    '"Корона",',
    '"Головной убор",'
)

config = config.replace(
    '"Орбита",',
    '"Кристаллы",'
)

config = config.replace(
    '"Сердце",',
    '"3D Сердце",'
)

config = config.replace(
    '"Галактика",',
    '"Галактика",'
)

config = config.replace(
    '"3D Крылья",',
    '"Крылья",'
)

cel_save("NovaConfig.java", config)

client = cel_read("NovaClient.java")

client = client.replace(
    "LUMINA 0.7.0",
    "CELESTIAL 0.8.0"
)

cel_save("NovaClient.java", client)

# ============================================================
# REMOVE OLD PARTICLE COSMETICS
# ============================================================

effects = cel_read("NovaEffects.java")

old_cosmetics = effects.index("// Crown")

effects = effects[:old_cosmetics] + r'''
        // CELESTIAL:
        // Cosmetics are now rendered as geometry.
    }
}
'''

cel_save("NovaEffects.java", effects)

# ============================================================
# CUSTOM MODEL ENGINE
# ============================================================

world = cel_read("NovaWorldRenderer.java")

world = cel_replace(
    world,
    "if (enabled[24]) {",
    r'''
                        if (enabled[25]) {
                            celestialHeadwear(
                                matrix,buffer,
                                x,y,z,yaw,time
                            );
                        }

                        if (enabled[26]) {
                            celestialOrbit(
                                matrix,buffer,
                                x,y,z,time
                            );
                        }

                        if (enabled[27]) {
                            celestialHeart(
                                matrix,buffer,
                                x,y,z,yaw,time
                            );
                        }

                        if (enabled[28]) {
                            celestialGalaxy(
                                matrix,buffer,
                                x,y,z,time
                            );
                        }

                        if (enabled[24]) {''',
    "cosmetic renderer registration"
)

world = cel_replace(
    world,
    "drawWings(\n                                matrix,",
    "celestialWings(\n                                matrix,",
    "new wing renderer"
)

world = cel_append(world, r'''

    // ========================================================
    // CELESTIAL 3D MODEL UTILITIES
    // ========================================================

    private static void face(
        Matrix4f m,
        VertexConsumer b,
        Vec3 a,
        Vec3 c,
        Vec3 d,
        Vec3 e,
        int color,
        int opacity
    ) {
        quad(
            m,b,
            a,c,d,e,
            color,color,
            opacity,opacity
        );
    }

    private static void triangle(
        Matrix4f m,
        VertexConsumer b,
        Vec3 a,
        Vec3 c,
        Vec3 d,
        int color,
        int opacity
    ) {
        face(
            m,b,
            a,c,d,d,
            color,opacity
        );
    }

    private static Vec3 circlePoint(
        double x,
        double y,
        double z,
        double angle,
        double radius
    ) {
        return new Vec3(
            x+Math.cos(angle)*radius,
            y,
            z+Math.sin(angle)*radius
        );
    }

    private static Vec3 localPoint(
        double x,
        double y,
        double z,
        double yaw,
        double horizontal,
        double vertical,
        double depth
    ) {
        return new Vec3(
            x+Math.cos(yaw)*horizontal
                +Math.sin(yaw)*depth,

            y+vertical,

            z+Math.sin(yaw)*horizontal
                -Math.cos(yaw)*depth
        );
    }

    // ========================================================
    // FACETED CRYSTAL
    // ========================================================

    private static void crystal(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double radius,
        double height,
        double rotation,
        int color,
        int opacity
    ) {
        int sides=6;

        Vec3 top=new Vec3(
            x,y+height,z
        );

        Vec3 bottom=new Vec3(
            x,y-height*0.85,z
        );

        for (int i=0;i<sides;i++) {
            double a=rotation+TAU*i/sides;

            double n=rotation+TAU*(i+1)/sides;

            Vec3 p=circlePoint(
                x,y,z,a,radius
            );

            Vec3 q=circlePoint(
                x,y,z,n,radius
            );

            int upper=i%2==0
                ? brighten(color,0.44)
                : color;

            int lower=i%2==0
                ? darken(color,0.18)
                : darken(color,0.4);

            triangle(
                m,b,
                top,p,q,
                upper,opacity
            );

            triangle(
                m,b,
                bottom,q,p,
                lower,opacity
            );
        }
    }

    // ========================================================
    // ORIGINAL MODEL: CELESTIAL CROWN
    // ========================================================

    private static void celestialHeadwear(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        double time
    ) {
        if (mode[25]==1) {
            celestialHat(
                m,b,x,y,z,time
            );
            return;
        }

        if (mode[25]==2) {
            celestialHorns(
                m,b,x,y,z,yaw,time
            );
            return;
        }

        int count=12;

        double radius=
            0.295+strength[25]*0.012;

        double base=y+1.89;

        double rotation=
            animations ? time*0.3 : 0;

        for (int i=0;i<count;i++) {
            double a=
                rotation+TAU*i/count;

            double n=
                rotation+TAU*(i+1)/count;

            double mid=(a+n)*0.5;

            int color=fx(
                25,i*360/count
            );

            Vec3 p1=circlePoint(
                x,base,z,a,radius
            );

            Vec3 p2=circlePoint(
                x,base,z,n,radius
            );

            Vec3 p3=circlePoint(
                x,base+0.095,z,
                n,radius+0.015
            );

            Vec3 p4=circlePoint(
                x,base+0.095,z,
                a,radius+0.015
            );

            quad(
                m,b,
                p1,p2,p3,p4,
                darken(color,0.36),
                color,
                240,255
            );

            double spikeHeight=
                i%2==0 ? 0.24 : 0.175;

            Vec3 tip=circlePoint(
                x,base+spikeHeight,z,
                mid,radius+0.028
            );

            triangle(
                m,b,
                p4,p3,tip,
                brighten(color,0.23),
                255
            );

            Vec3 innerTip=circlePoint(
                x,base+spikeHeight-0.015,
                z,mid,radius-0.019
            );

            triangle(
                m,b,
                p3,p4,innerTip,
                darken(color,0.26),
                255
            );

            if (i%2==0) {
                Vec3 gem=circlePoint(
                    x,base+0.09,z,
                    mid,radius+0.038
                );

                crystal(
                    m,b,
                    gem.x,gem.y,gem.z,
                    0.026,0.046,
                    rotation,
                    brighten(color,0.65),
                    255
                );
            }
        }

        band(
            m,b,25,
            x,base+0.006,z,
            radius-0.018,
            radius+0.022,
            0,0.008,
            180,255
        );
    }

    // ========================================================
    // ORIGINAL MODEL: CHINA HAT
    // ========================================================

    private static void celestialHat(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double time
    ) {
        int count=64;

        double radius=
            0.47+strength[25]*0.039;

        double base=y+1.91;

        double height=
            0.24+strength[25]*0.012;

        Vec3 center=new Vec3(
            x,base+height,z
        );

        Vec3 innerCenter=new Vec3(
            x,base+height-0.035,z
        );

        for (int i=0;i<count;i++) {
            double a=TAU*i/count;
            double n=TAU*(i+1)/count;

            Vec3 p=circlePoint(
                x,base,z,a,radius
            );

            Vec3 q=circlePoint(
                x,base,z,n,radius
            );

            Vec3 p2=circlePoint(
                x,base-0.027,z,
                a,radius
            );

            Vec3 q2=circlePoint(
                x,base-0.027,z,
                n,radius
            );

            int c=fx(
                25,i*360/count
            );

            int shade=i%8==0
                ? brighten(c,0.32)
                : darken(c,0.06);

            triangle(
                m,b,
                center,p,q,
                shade,175
            );

            triangle(
                m,b,
                innerCenter,q2,p2,
                darken(c,0.42),
                165
            );

            face(
                m,b,
                p,q,q2,p2,
                brighten(c,0.35),
                235
            );
        }

        band(
            m,b,25,
            x,base+0.008,z,
            radius-0.025,
            radius+0.01,
            0,0,
            175,245
        );

        band(
            m,b,25,
            x,base,z,
            radius+0.01,
            radius+0.09,
            0,0,
            75,0
        );

        crystal(
            m,b,
            x,base+height+0.025,z,
            0.035,0.055,
            animations ? time : 0,
            fx(25,0),245
        );
    }

    // ========================================================
    // ORIGINAL MODEL: CRYSTAL HORNS
    // ========================================================

    private static void celestialHorns(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        double time
    ) {
        double size=
            0.65+strength[25]*0.075;

        for (int side=-1;side<=1;side+=2) {
            int segments=8;
            int sides=6;

            for (int i=0;i<segments;i++) {
                double t=i/(double)segments;

                double n=(i+1)/(double)segments;

                Vec3 a=localPoint(
                    x,y,z,yaw,
                    side*(0.19+Math.sin(
                        t*Math.PI*0.75
                    )*0.22*size),
                    1.69+t*0.42*size,
                    0.02+t*t*0.19
                );

                Vec3 end=localPoint(
                    x,y,z,yaw,
                    side*(0.19+Math.sin(
                        n*Math.PI*0.75
                    )*0.22*size),
                    1.69+n*0.42*size,
                    0.02+n*n*0.19
                );

                double r1=
                    0.105*(1-t)*size;

                double r2=
                    0.105*(1-n)*size;

                int c=fx(
                    25,i*20
                );

                for (int j=0;j<sides;j++) {
                    double u=TAU*j/sides;
                    double v=TAU*(j+1)/sides;

                    Vec3 p=circlePoint(
                        a.x,a.y,a.z,u,r1
                    );

                    Vec3 q=circlePoint(
                        a.x,a.y,a.z,v,r1
                    );

                    Vec3 r=circlePoint(
                        end.x,end.y,end.z,v,r2
                    );

                    Vec3 s=circlePoint(
                        end.x,end.y,end.z,u,r2
                    );

                    int color=j%2==0
                        ? c
                        : darken(c,0.25);

                    quad(
                        m,b,
                        p,q,r,s,
                        darken(color,0.35*(1-t)),
                        brighten(color,n*0.3),
                        255,255
                    );
                }
            }
        }
    }

    // ========================================================
    // FLOATING CRYSTAL ORBIT
    // ========================================================

    private static void celestialOrbit(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double time
    ) {
        double t=animations
            ? time
            : 0;

        int count=mode[26]==0
            ? 4
            : mode[26]==1 ? 6 : 3;

        double radius=
            0.58+strength[26]*0.064;

        for (int i=0;i<count;i++) {
            double a=
                t*1.55+TAU*i/count;

            double px=x+Math.cos(a)*radius;

            double pz=z+Math.sin(a)*radius;

            double py=y+1.05+
                Math.sin(a*2+t)*0.32;

            if (mode[26]==1) {
                py=y+0.95+Math.sin(a)*0.56;
            }

            if (mode[26]==2) {
                py=y+1.16+
                    Math.cos(a*3)*0.23;
            }

            double size=mode[26]==2
                ? 0.12
                : 0.073;

            crystal(
                m,b,
                px,py,pz,
                size,size*1.95,
                t*2+i,
                fx(26,i*360/count),
                235
            );

            crystal(
                m,b,
                px,py,pz,
                size*1.38,
                size*2.35,
                -t+i,
                fx(26,i*360/count),
                42
            );
        }
    }

    // ========================================================
    // FACETED HEART
    // ========================================================

    private static Vec3 heartPoint(
        double x,
        double y,
        double z,
        double yaw,
        double a,
        double scale
    ) {
        double h=
            16*Math.pow(
                Math.sin(a),3
            )/32.0;

        double v=(
            13*Math.cos(a)
            -5*Math.cos(2*a)
            -2*Math.cos(3*a)
            -Math.cos(4*a)
        )/32.0;

        return localPoint(
            x,y,z,yaw,
            h*scale,
            v*scale,
            0
        );
    }

    private static void celestialHeart(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        double time
    ) {
        double scale=
            0.26+strength[27]*0.052;

        if (animations) {
            scale*=1+Math.sin(time*4)*0.055;
        }

        double base=mode[27]==1
            ? 2.43
            : 1.26;

        double depth=mode[27]==1
            ? 0.0
            : 0.47;

        Vec3 center=localPoint(
            x,y,z,yaw,
            0,base,depth
        );

        double turn=mode[27]==2 && animations
            ? time*1.25
            : yaw;

        Vec3 front=localPoint(
            center.x,center.y,center.z,
            turn,
            0,0,-scale*0.18
        );

        Vec3 back=localPoint(
            center.x,center.y,center.z,
            turn,
            0,0,scale*0.18
        );

        int count=32;

        for (int i=0;i<count;i++) {
            Vec3 p=heartPoint(
                center.x,center.y,center.z,
                turn,
                TAU*i/count,
                scale
            );

            Vec3 q=heartPoint(
                center.x,center.y,center.z,
                turn,
                TAU*(i+1)/count,
                scale
            );

            int c=fx(
                27,i*360/count
            );

            int shade=i%3==0
                ? brighten(c,0.28)
                : c;

            triangle(
                m,b,
                front,p,q,
                shade,235
            );

            triangle(
                m,b,
                back,q,p,
                darken(c,0.25),
                230
            );
        }
    }

    // ========================================================
    // CRYSTAL GALAXY
    // ========================================================

    private static void celestialGalaxy(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double time
    ) {
        double t=animations
            ? time
            : 0;

        int arms=mode[28]==0
            ? 2
            : mode[28]==1 ? 3 : 4;

        int count=4+strength[28];

        for (int arm=0;arm<arms;arm++) {
            for (int i=0;i<count;i++) {
                double progress=
                    i/(double)count;

                double a=
                    t*1.3+
                    TAU*arm/arms+
                    progress*4.2;

                double radius=
                    0.28+progress*0.9;

                double px=
                    x+Math.cos(a)*radius;

                double py=
                    y+0.24+
                    progress*0.36+
                    Math.sin(a+t)*0.12;

                double pz=
                    z+Math.sin(a)*radius;

                double size=
                    0.021+
                    (1-progress)*0.027;

                crystal(
                    m,b,
                    px,py,pz,
                    size,size*1.2,
                    t*2+i,
                    fx(28,arm*90+i*22),
                    215
                );
            }
        }
    }

    // ========================================================
    // NEW WING ENGINE
    // ========================================================

    private static void celestialWings(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        double time
    ) {
        double scale=
            0.7+strength[24]*0.082;

        double flap=animations
            ? Math.sin(time*3.1)*0.22
            : 0.0;

        double lift=animations
            ? Math.cos(time*3.1)*0.045
            : 0.0;

        for (int side=-1;side<=1;side+=2) {
            if (mode[24]==1) {
                demonWing(
                    m,b,x,y,z,yaw,
                    side,scale,flap,lift
                );
            } else if (mode[24]==2) {
                crystalWing(
                    m,b,x,y,z,yaw,
                    side,scale,flap,lift
                );
            } else {
                angelWing(
                    m,b,x,y,z,yaw,
                    side,scale,flap,lift
                );
            }
        }
    }

    // ========================================================
    // ANGEL WINGS
    // ========================================================

    private static void angelWing(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        int side,
        double scale,
        double flap,
        double lift
    ) {
        for (int layer=0;layer<3;layer++) {
            int count=10-layer*2;

            for (int i=0;i<count;i++) {
                double t=i/(double)count;

                double n=(i+1)/(double)count;

                double horizontal=
                    (0.13+t*0.98)*scale;

                double next=
                    (0.13+n*0.98)*scale;

                double vertical=
                    1.42+
                    Math.sin(t*Math.PI)*0.48
                    +t*0.15
                    -layer*0.105
                    +lift*t;

                double nextVertical=
                    1.42+
                    Math.sin(n*Math.PI)*0.48
                    +n*0.15
                    -layer*0.105
                    +lift*n;

                double depth=
                    0.2+t*(0.52+flap)
                    +layer*0.045;

                double length=
                    (0.33+t*0.45)
                    *scale
                    *(1-layer*0.18);

                Vec3 a=wingPoint(
                    x,y,z,yaw,side,
                    horizontal,
                    vertical,
                    depth
                );

                Vec3 c=wingPoint(
                    x,y,z,yaw,side,
                    next+0.035,
                    nextVertical,
                    depth+0.04
                );

                Vec3 tip=wingPoint(
                    x,y,z,yaw,side,
                    next+0.17*scale,
                    nextVertical-length,
                    depth+0.19
                );

                Vec3 mid=wingPoint(
                    x,y,z,yaw,side,
                    horizontal+0.07*scale,
                    vertical-length*0.58,
                    depth+0.14
                );

                Vec3 ridge=wingPoint(
                    x,y,z,yaw,side,
                    (horizontal+next)*0.5+0.04,
                    vertical-length*0.33,
                    depth+0.045
                );

                int color=fx(
                    24,layer*35+i*8
                );

                int base=layer==0
                    ? color
                    : brighten(color,layer*0.1);

                triangle(
                    m,b,
                    a,c,ridge,
                    brighten(base,0.37),
                    248
                );

                triangle(
                    m,b,
                    c,tip,ridge,
                    base,240
                );

                triangle(
                    m,b,
                    tip,mid,ridge,
                    darken(base,0.18),
                    235
                );

                triangle(
                    m,b,
                    mid,a,ridge,
                    brighten(base,0.14),
                    245
                );

                face(
                    m,b,
                    mid,tip,c,a,
                    darken(base,0.1),
                    200
                );
            }
        }
    }

    // ========================================================
    // DEMON WINGS
    // ========================================================

    private static void demonWing(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        int side,
        double scale,
        double flap,
        double lift
    ) {
        Vec3 root=wingPoint(
            x,y,z,yaw,side,
            0.15,1.35,0.19
        );

        Vec3 joint=wingPoint(
            x,y,z,yaw,side,
            0.57*scale,
            1.92+lift,
            0.36+flap*0.42
        );

        int count=5;

        for (int i=0;i<count;i++) {
            double t=i/(double)count;

            double n=(i+1)/(double)count;

            Vec3 p=wingPoint(
                x,y,z,yaw,side,
                (0.32+t*1.14)*scale,
                0.87+t*0.49+lift,
                0.36+t*(0.38+flap)
            );

            Vec3 q=wingPoint(
                x,y,z,yaw,side,
                (0.32+n*1.14)*scale,
                0.87+n*0.49+lift,
                0.36+n*(0.38+flap)
            );

            Vec3 notch=wingPoint(
                x,y,z,yaw,side,
                (0.32+(t+n)*0.57)*scale,
                1.04+(t+n)*0.245+lift,
                0.38+(t+n)*0.5*(0.38+flap)
            );

            int color=fx(
                24,i*19
            );

            int membrane=
                darken(color,0.42);

            triangle(
                m,b,
                joint,p,notch,
                membrane,205
            );

            triangle(
                m,b,
                joint,notch,q,
                darken(color,0.25),
                210
            );

            Vec3 offset=new Vec3(
                Math.cos(yaw)*0.024,
                0.024,
                Math.sin(yaw)*0.024
            );

            face(
                m,b,
                joint,
                joint.add(offset),
                p.add(offset),
                p,
                brighten(color,0.25),
                255
            );

            crystal(
                m,b,
                p.x,p.y,p.z,
                0.033,0.09,
                i,color,250
            );

            if (i==0) {
                triangle(
                    m,b,
                    root,joint,p,
                    darken(color,0.32),
                    225
                );
            }

            if (i==count-1) {
                Vec3 tip=wingPoint(
                    x,y,z,yaw,side,
                    1.53*scale,
                    1.73+lift,
                    0.86+flap
                );

                triangle(
                    m,b,
                    joint,q,tip,
                    color,230
                );

                crystal(
                    m,b,
                    tip.x,tip.y,tip.z,
                    0.045,0.14,
                    i,
                    brighten(color,0.32),
                    255
                );
            }
        }

        crystal(
            m,b,
            joint.x,joint.y,joint.z,
            0.075,0.16,
            0,fx(24,0),255
        );
    }

    // ========================================================
    // CRYSTAL WINGS
    // ========================================================

    private static void crystalWing(
        Matrix4f m,
        VertexConsumer b,
        double x,
        double y,
        double z,
        double yaw,
        int side,
        double scale,
        double flap,
        double lift
    ) {
        int count=9;

        for (int i=0;i<count;i++) {
            double t=i/(double)(count-1);

            double angle=
                -0.88+t*1.9;

            double length=
                (0.7+Math.sin(
                    t*Math.PI
                )*0.5)*scale;

            double rootH=0.17+t*0.15;

            double rootV=1.26+t*0.28;

            double depth=
                0.25+t*0.11;

            Vec3 base=wingPoint(
                x,y,z,yaw,side,
                rootH,rootV,depth
            );

            Vec3 tip=wingPoint(
                x,y,z,yaw,side,
                rootH+Math.cos(angle)*length,
                rootV+Math.sin(angle)*length+lift,
                depth+0.34+flap
            );

            Vec3 center=base.lerp(
                tip,0.57
            );

            double radius=
                0.07+Math.sin(
                    t*Math.PI
                )*0.034;

            Vec3 a=center.add(
                0,radius,0
            );

            Vec3 c=center.add(
                Math.sin(yaw)*radius,
                0,
                -Math.cos(yaw)*radius
            );

            Vec3 d=center.add(
                0,-radius,0
            );

            Vec3 e=center.add(
                -Math.sin(yaw)*radius,
                0,
                Math.cos(yaw)*radius
            );

            Vec3[] ring={
                a,c,d,e
            };

            int color=fx(
                24,i*23
            );

            for (int j=0;j<4;j++) {
                Vec3 p=ring[j];

                Vec3 q=ring[(j+1)%4];

                int shade=j%2==0
                    ? brighten(color,0.42)
                    : color;

                triangle(
                    m,b,
                    tip,p,q,
                    shade,218
                );

                triangle(
                    m,b,
                    base,q,p,
                    darken(color,0.23),
                    235
                );
            }
        }
    }

''')

cel_save("NovaWorldRenderer.java", world)

# ============================================================
# NEW UI RENDERING UTILITIES
# ============================================================

render = cel_read("NovaRender.java")

render = cel_append(render, r'''

    public static void celestialCard(
        GuiGraphics g,
        int x,
        int y,
        int w,
        int h,
        int color,
        boolean active,
        float hover
    ) {
        int border=active
            ? alpha(color,78+(int)(hover*65))
            : alpha(0x77778B,45+(int)(hover*55));

        if (active && shadows && hover>0.2f) {
            glow(
                g,x,y,w,h,color
            );
        }

        rounded(
            g,x,y,w,h,
            6,border
        );

        int brightness=
            17+(int)(hover*10);

        int bg=0xFF000000
            |(brightness<<16)
            |(brightness<<8)
            |(brightness+8);

        rounded(
            g,x+1,y+1,
            w-2,h-2,
            5,bg
        );

        if (active) {
            rounded(
                g,x+1,y+1,
                w-2,h-2,
                5,alpha(color,15)
            );

            rounded(
                g,x+2,y+6,
                2,h-12,
                1,alpha(color,215)
            );
        }

        g.fill(
            x+8,y+1,
            x+w-8,y+2,
            0x12FFFFFF
        );
    }

    public static void celestialCategory(
        GuiGraphics g,
        int x,
        int y,
        int index,
        int color
    ) {
        switch (index) {

            case 0 -> {
                for (int i=0;i<7;i++) {
                    g.fill(
                        x+i,y+i,
                        x+i+2,y+i+2,
                        color
                    );

                    g.fill(
                        x+6-i,y+i,
                        x+8-i,y+i+2,
                        color
                    );
                }
            }

            case 1 -> {
                for (int i=0;i<4;i++) {
                    g.fill(
                        x+i,y+i,
                        x+i+2,y+i+2,
                        color
                    );

                    g.fill(
                        x+6-i,y+i,
                        x+8-i,y+i+2,
                        color
                    );
                }

                g.fill(
                    x+3,y+3,
                    x+5,y+8,
                    color
                );
            }

            case 2 -> {
                rounded(
                    g,x+2,y,
                    5,4,2,color
                );

                rounded(
                    g,x,y+5,
                    9,4,2,color
                );
            }

            case 3 -> {
                rounded(
                    g,x,y+1,
                    9,6,3,color
                );

                rounded(
                    g,x+3,y+2,
                    3,4,1,0xFF16161E
                );
            }

            case 4 -> {
                rounded(
                    g,x,y,
                    9,9,4,color
                );

                g.fill(
                    x+1,y+4,
                    x+8,y+5,
                    0xFF16161E
                );

                g.fill(
                    x+4,y+1,
                    x+5,y+8,
                    0xFF16161E
                );
            }

            case 5 -> {
                logo(
                    g,x+4,y+4,color
                );
            }

            case 6 -> {
                rounded(
                    g,x,y,
                    4,4,1,color
                );

                rounded(
                    g,x+5,y,
                    4,4,1,color
                );

                rounded(
                    g,x,y+5,
                    4,4,1,color
                );

                rounded(
                    g,x+5,y+5,
                    4,4,1,color
                );
            }

            case 7 -> {
                rounded(
                    g,x,y+1,
                    4,4,2,
                    0xFFFF8CAA
                );

                rounded(
                    g,x+5,y+1,
                    4,4,2,
                    0xFF85DFFF
                );

                rounded(
                    g,x+2,y+5,
                    5,4,2,
                    0xFFC19AFF
                );
            }

            default -> {
                for (int i=0;i<3;i++) {
                    int py=y+i*3;

                    g.fill(
                        x,py+1,
                        x+9,py+2,
                        color
                    );

                    int px=x+(i%2==0 ? 2 : 5);

                    rounded(
                        g,px,py,
                        3,3,1,color
                    );
                }
            }
        }
    }

''')

cel_save("NovaRender.java", render)

# ============================================================
# MENU CELESTIAL
# ============================================================

screen = cel_read("NovaScreen.java")

screen = screen.replace(
    'private int category=0;',
    '''private static int rememberedCategory=0;
    private int category=rememberedCategory;'''
)

screen = screen.replace(
    'category=i;\n                selected=-1;',
    '''category=i;
                rememberedCategory=i;
                selected=-1;'''
)

screen = screen.replace(
    '"LUMINA"',
    '"CELESTIAL"'
)

screen = screen.replace(
    '"LUMINA  /  Правый Shift"',
    '"CELESTIAL  /  Правый Shift"'
)

screen = screen.replace(
    '0x8804070D',
    '0x9C030409'
)

screen = screen.replace(
    '0x0B0B11',
    '0x090A10'
)

screen = screen.replace(
    '0xBE111119',
    '0xD20E0F18'
)

screen = screen.replace(
    '0xFF92929F',
    '0xFFA0A1B3'
)

screen = cel_replace(
    screen,
    'text(g,"NOVA",x+35,y+10,WHITE);',
    r'''
        text(
            g,"NOVA",
            x+34,y+9,WHITE
        );

        g.fill(
            x+34,y+19,
            x+79,y+20,
            alpha(accent,62)
        );
''',
    "new menu logo"
)

screen = screen.replace(
    'x+35,y+21,',
    'x+34,y+22,'
)

screen = cel_replace(
    screen,
    '''text(
                g,CATEGORIES[i],
                bx+7,by+5,
                active ? accent :
                over ? WHITE : MUTED
            );''',
    r'''
            int categoryColor=active
                ? accent
                : over ? WHITE : MUTED;

            celestialCategory(
                g,bx+6,by+4,
                i,categoryColor
            );

            text(
                g,
                fit(CATEGORIES[i],60),
                bx+19,by+5,
                categoryColor
            );

            if (active) {
                rounded(
                    g,bx+75,by+6,
                    2,5,1,accent
                );
            }
''',
    "category icons"
)

screen = cel_section(
    screen,
    "if (enabled[id]) {\n                rounded(",
    'text(\n                g,\n                fit(NAMES[id],89),',
    r'''
            celestialCard(
                g,bx,by,
                100,26,
                accent,
                enabled[id],
                hover[id]
            );

            '''
)

screen = screen.replace(
    "fit(NAMES[id],89)",
    "fit(NAMES[id],88)"
)

screen = screen.replace(
    "bx+5,by+4,",
    "bx+7,by+4,"
)

screen = screen.replace(
    "bx+6,by+16,",
    "bx+8,by+16,"
)

screen = screen.replace(
    "bx+15,by+14,",
    "bx+17,by+14,"
)

screen = screen.replace(
    '"ЛКМ: вкл/выкл   ПКМ: настройки"',
    '"ЛКМ: включить  /  ПКМ: настроить"'
)

screen = cel_replace(
    screen,
    "private String modeName(int id) {",
    r'''
private String modeName(int id) {

        if (id==25) {
            return switch (mode[id]) {
                case 1 -> "China Hat";
                case 2 -> "Рога";
                default -> "Корона";
            };
        }

        if (id==26) {
            return switch (mode[id]) {
                case 1 -> "Наклонная";
                case 2 -> "Крупные";
                default -> "Орбита";
            };
        }

        if (id==27) {
            return switch (mode[id]) {
                case 1 -> "Над головой";
                case 2 -> "Вращение";
                default -> "За спиной";
            };
        }

        if (id==28) {
            return switch (mode[id]) {
                case 1 -> "Три луча";
                case 2 -> "Четыре луча";
                default -> "Два луча";
            };
        }

        if (id==33) {
            return switch (mode[id]) {
                case 1 -> "Справа";
                case 2 -> "Компактная";
                default -> "Над панелью";
            };
        }

''',
    "cosmetics settings"
)

screen = cel_section(
    screen,
    "if (id==24) {\n            return switch",
    "if (id==29) {",
    r'''
        if (id==24) {
            return switch (mode[id]) {
                case 1 -> "Демон";
                case 2 -> "Кристалл";
                default -> "Ангел";
            };
        }

        '''
)

screen = screen.replace(
    'id==23 || id==24',
    'id>=23 && id<=28'
)

screen = screen.replace(
    '"Интенсивность: "',
    '"Сила эффекта: "'
)

screen = screen.replace(
    '"Параметры зависят от функции"',
    '"ЛКМ по режиму для переключения"'
)

screen = screen.replace(
    '"Независимые цвета"',
    '"Персонализация NOVA"'
)

screen = screen.replace(
    '"Быстрые темы"',
    '"Коллекция тем"'
)

screen = screen.replace(
    '"Лил."',
    '"Аметист"'
)

screen = screen.replace(
    '"Снег"',
    '"Белая"'
)

screen = screen.replace(
    '"Лёд"',
    '"Мороз"'
)

screen = screen.replace(
    '"Настройки сохраняются сами"',
    '"Автосохранение включено"'
)

# Improved feature panel

screen = cel_replace(
    screen,
    "panel(g,x+100,y+42,205,164);",
    r'''
        glow(
            g,x+101,y+43,
            203,162,c
        );

        panel(
            g,x+100,y+42,
            205,164
        );

        rounded(
            g,x+104,y+47,
            197,20,5,
            alpha(c,18)
        );

        g.fill(
            x+110,y+70,
            x+294,y+71,
            0x20FFFFFF
        );

        g.fill(
            x+110,y+122,
            x+294,y+123,
            0x20FFFFFF
        );
''',
    "feature panel"
)

# Main panel accent

screen = cel_replace(
    screen,
    "// Main area",
    r'''
        rounded(
            g,x+101,y+29,
            32,2,1,
            accent
        );

        // Main area
''',
    "header accent"
)

cel_save("NovaScreen.java", screen)

# ============================================================
# ARMOR HUD WITH REAL ITEM ICONS
# ============================================================

hud = cel_read("NovaHud.java")

hud = cel_section(
    hud,
    "// Armor durability",
    "// Active potion effects",
    r'''
        // CELESTIAL ARMOR HUD

        if (enabled[33]) {
            EquipmentSlot[] armorSlots={
                EquipmentSlot.HEAD,
                EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,
                EquipmentSlot.FEET
            };

            int armorMode=mode[33];

            int cell=armorMode==2
                ? 20
                : 28;

            int fullWidth=cell*4+8;

            int startX=cx-fullWidth/2;

            int startY=h-102;

            boolean hasArmor=false;

            for (EquipmentSlot slot:armorSlots) {
                if (!p.getItemBySlot(slot).isEmpty()) {
                    hasArmor=true;
                    break;
                }
            }

            if (hasArmor) {
                if (armorMode!=1) {
                    panel(
                        g,startX,startY,
                        fullWidth,
                        armorMode==2 ? 25 : 34
                    );
                }

                for (int i=0;i<armorSlots.length;i++) {
                    var stack=p.getItemBySlot(
                        armorSlots[i]
                    );

                    int bx=armorMode==1
                        ? w-42
                        : startX+4+i*cell;

                    int by=armorMode==1
                        ? h/2-65+i*34
                        : startY+2;

                    if (armorMode==1) {
                        panel(
                            g,bx,by,
                            35,32
                        );
                    }

                    if (stack.isEmpty()) continue;

                    int max=stack.getMaxDamage();

                    float ratio=max<=0
                        ? 1
                        : Math.max(
                            0,
                            Math.min(
                                1,
                                (max-stack.getDamageValue())
                                /(float)max
                            )
                        );

                    int percentage=
                        Math.round(ratio*100);

                    int color=ratio>0.65f
                        ? 0xFF75FFAD
                        : ratio>0.3f
                        ? 0xFFFFD777
                        : 0xFFFF657D;

                    int area=armorMode==1
                        ? 35
                        : cell;

                    int iconX=bx+(area-16)/2;

                    g.renderItem(
                        stack,iconX,by+1
                    );

                    int barWidth=area-6;

                    rounded(
                        g,bx+3,by+18,
                        barWidth,2,1,
                        0xFF30303B
                    );

                    rounded(
                        g,bx+3,by+18,
                        Math.round(barWidth*ratio),
                        2,1,color
                    );

                    if (armorMode!=2) {
                        String percent=
                            percentage+"%";

                        text(
                            g,percent,
                            bx+(area-width(percent))/2,
                            by+21,
                            color
                        );
                    }
                }
            }
        }

        '''
)

cel_save("NovaHud.java", hud)

# ============================================================
# CLEANUP AND VALIDATION
# ============================================================

for file in sorted(cjava.glob("*.java")):
    source = file.read_text(encoding="utf-8")

    if not source.strip():
        raise RuntimeError(
            "Empty source: " + str(file)
        )

    if source.count("{") != source.count("}"):
        raise RuntimeError(
            "Unbalanced Java braces: " + str(file)
        )

    print(
        "[CELESTIAL]",
        file.name,
        len(source.splitlines()),
        "lines"
    )

print("========================================")
print("NOVA VISUALS 0.8.0 CELESTIAL")
print("Custom cosmetic models generated")
print("Angel / Demon / Crystal wings")
print("Crown / China Hat / Crystal horns")
print("Orbit / Heart / Galaxy")
print("Updated Russian interface")
print("Armor HUD with item icons")
print("Ready for Gradle compilation")
print("========================================")


# ============================================================
# NOVA VISUALS 0.9.0 STELLAR
# Requires NOVA 0.8.0 CELESTIAL
# Minecraft 1.21.11 Fabric
# ============================================================

from pathlib import Path
import json

print("[STELLAR] Installing NOVA Visuals 0.9.0")

sroot = Path("NOVA-Visuals")
sjava = sroot / "src/main/java/dev/nova"
sresources = sroot / "src/main/resources"


def stellar_read(name):
    return (sjava / name).read_text(encoding="utf-8")


def stellar_save(name, source):
    path = sjava / name
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        source.strip() + "\n",
        encoding="utf-8"
    )


def stellar_replace(source, old, new, label):
    if old not in source:
        raise RuntimeError(
            "[STELLAR] Missing source marker: " + label
        )

    return source.replace(old, new, 1)


# ============================================================
# METADATA
# ============================================================

metadata_path = sresources / "fabric.mod.json"

metadata = json.loads(
    metadata_path.read_text(encoding="utf-8")
)

metadata["version"] = "0.9.0"

metadata["description"] = (
    "STELLAR - Visual customization and personal controls"
)

mixins = metadata.setdefault("mixins", [])

if "novavisuals.mixins.json" not in mixins:
    mixins.append("novavisuals.mixins.json")

metadata_path.write_text(
    json.dumps(
        metadata,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

mixin_config = {
    "required": True,
    "package": "dev.nova.mixin",
    "compatibilityLevel": "JAVA_21",
    "client": [
        "MinecraftInvoker"
    ],
    "injectors": {
        "defaultRequire": 1
    }
}

(sresources / "novavisuals.mixins.json").write_text(
    json.dumps(mixin_config, indent=4),
    encoding="utf-8"
)

config = stellar_read("NovaConfig.java")

config = config.replace(
    'VERSION = "0.8.0"',
    'VERSION = "0.9.0"'
)

stellar_save("NovaConfig.java", config)

# ============================================================
# VANILLA ATTACK INVOKER
# ============================================================

stellar_save("mixin/MinecraftInvoker.java", r'''
package dev.nova.mixin;

import net.minecraft.client.Minecraft;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(Minecraft.class)
public interface MinecraftInvoker {

    @Invoker("startAttack")
    boolean nova$startAttack();
}
''')

# ============================================================
# STELLAR SETTINGS
# ============================================================

stellar_save("StellarConfig.java", r'''
package dev.nova;

import java.nio.file.Path;
import java.nio.file.Files;
import java.util.Properties;

import net.fabricmc.loader.api.FabricLoader;

public final class StellarConfig {

    public static final Path DIRECTORY =
        FabricLoader.getInstance()
            .getConfigDir()
            .resolve("NOVA");

    public static final Path WALLPAPERS =
        DIRECTORY.resolve("wallpapers");

    public static final Path CONFIGS =
        DIRECTORY.resolve("configs");

    public static final Path SOUNDS =
        DIRECTORY.resolve("sounds");

    private static final Path FILE =
        DIRECTORY.resolve("stellar.properties");

    public static final String[] NAMES = {
        "MaceSwap",
        "SpearSwap",
        "ShieldBreak"
    };

    public static final boolean[] active = {
        false,false,false
    };

    public static final boolean[] restore = {
        true,true,true
    };

    public static final int[] keys = {
        -1,-1,-1
    };

    public static final int[] delay = {
        2,3,3
    };

    public static int spearMode=0;

    public static boolean fallCheck=true;

    public static int fallHeight=2;

    public static boolean wallpaperEnabled=false;

    public static int darkness=55;

    public static String wallpaper="";

    public static boolean macroStatus=true;

    private static int number(
        Properties p,
        String name,
        int fallback,
        int min,
        int max
    ) {
        try {
            int v=Integer.parseInt(
                p.getProperty(name,""+fallback)
            );

            return Math.max(
                min,Math.min(max,v)
            );
        } catch (Exception ignored) {
            return fallback;
        }
    }

    public static void load() {
        try {
            Files.createDirectories(DIRECTORY);
            Files.createDirectories(WALLPAPERS);
            Files.createDirectories(CONFIGS);
            Files.createDirectories(SOUNDS);

            if (!Files.exists(FILE)) {
                save();
                return;
            }

            Properties p=new Properties();

            try (var input=Files.newInputStream(FILE)) {
                p.load(input);
            }

            for (int i=0;i<3;i++) {
                active[i]=Boolean.parseBoolean(
                    p.getProperty("active."+i,"false")
                );

                restore[i]=Boolean.parseBoolean(
                    p.getProperty("restore."+i,"true")
                );

                keys[i]=number(
                    p,"key."+i,-1,-1,348
                );

                delay[i]=number(
                    p,"delay."+i,delay[i],1,10
                );
            }

            spearMode=number(
                p,"spearMode",0,0,1
            );

            fallHeight=number(
                p,"fallHeight",2,1,20
            );

            fallCheck=Boolean.parseBoolean(
                p.getProperty("fallCheck","true")
            );

            wallpaperEnabled=Boolean.parseBoolean(
                p.getProperty("wallpaperEnabled","false")
            );

            darkness=number(
                p,"darkness",55,0,100
            );

            wallpaper=p.getProperty(
                "wallpaper",""
            );

            macroStatus=Boolean.parseBoolean(
                p.getProperty("macroStatus","true")
            );

        } catch (Exception e) {
            System.err.println(
                "[NOVA] Settings error: "+e
            );
        }
    }

    public static void save() {
        try {
            Files.createDirectories(DIRECTORY);

            Properties p=new Properties();

            for (int i=0;i<3;i++) {
                p.setProperty(
                    "active."+i,
                    ""+active[i]
                );

                p.setProperty(
                    "restore."+i,
                    ""+restore[i]
                );

                p.setProperty(
                    "key."+i,
                    ""+keys[i]
                );

                p.setProperty(
                    "delay."+i,
                    ""+delay[i]
                );
            }

            p.setProperty(
                "spearMode",""+spearMode
            );

            p.setProperty(
                "fallHeight",""+fallHeight
            );

            p.setProperty(
                "fallCheck",""+fallCheck
            );

            p.setProperty(
                "wallpaperEnabled",
                ""+wallpaperEnabled
            );

            p.setProperty(
                "wallpaper",wallpaper
            );

            p.setProperty(
                "darkness",""+darkness
            );

            p.setProperty(
                "macroStatus",""+macroStatus
            );

            try (var out=Files.newOutputStream(FILE)) {
                p.store(out,"NOVA STELLAR");
            }

        } catch (Exception e) {
            System.err.println(
                "[NOVA] Save error: "+e
            );
        }
    }
}
''')

# ============================================================
# MACRO ENGINE
# ============================================================

stellar_save("NovaMacros.java", r'''
package dev.nova;

import org.lwjgl.glfw.GLFW;

import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.EntityHitResult;

import dev.nova.mixin.MinecraftInvoker;

public final class NovaMacros {

    private static final boolean[] previous = {
        false,false,false
    };

    private static int running=-1;

    private static int originalSlot=-1;
    private static int selectedSlot=-1;

    private static int firstSlot=-1;
    private static int secondSlot=-1;

    private static int stage=0;
    private static int wait=0;

    private static LivingEntity lockedTarget;

    private static Object owner;
    private static Object world;

    private static String status="";
    private static long statusTime;

    public static String status() {
        if (!StellarConfig.macroStatus) {
            return "";
        }

        if (System.currentTimeMillis()-statusTime>1800) {
            return "";
        }

        return status;
    }

    private static void message(String text) {
        status=text;
        statusTime=System.currentTimeMillis();
    }

    private static int find(
        Minecraft mc,
        int type
    ) {
        if (mc.player==null) {
            return -1;
        }

        var inventory=mc.player.getInventory();

        for (int i=0;i<9;i++) {
            ItemStack stack=inventory.getItem(i);

            if (stack.isEmpty()) continue;

            if (type==0 && stack.is(Items.MACE)) {
                return i;
            }

            String id=BuiltInRegistries.ITEM
                .getKey(stack.getItem())
                .getPath();

            if (type==1 &&
                (id.endsWith("_spear")
                || id.equals("spear"))) {

                return i;
            }

            if (type==2 &&
                id.endsWith("_axe")) {

                return i;
            }
        }

        return -1;
    }

    private static LivingEntity target(
        Minecraft mc
    ) {
        if (mc.hitResult instanceof EntityHitResult hit &&
            hit.getEntity() instanceof LivingEntity living &&
            living.isAlive() &&
            living!=mc.player) {

            return living;
        }

        return null;
    }

    private static void reset() {
        running=-1;
        originalSlot=-1;
        selectedSlot=-1;
        firstSlot=-1;
        secondSlot=-1;
        stage=0;
        wait=0;
        lockedTarget=null;

        owner=null;
        world=null;
    }

    private static void select(
        Minecraft mc,
        int slot
    ) {
        if (mc.player==null ||
            slot<0 || slot>8) return;

        mc.player.getInventory()
            .setSelectedSlot(slot);

        selectedSlot=slot;
    }

    private static void finish(
        Minecraft mc,
        String result
    ) {
        if (running>=0 &&
            mc.player!=null &&
            mc.player==owner &&
            mc.level==world &&
            originalSlot>=0 &&
            StellarConfig.restore[running] &&
            mc.player.getInventory()
                .getSelectedSlot()==selectedSlot) {

            select(mc,originalSlot);
        }

        if (result!=null && !result.isEmpty()) {
            message(result);
        }

        reset();
    }

    private static boolean falling(
        Minecraft mc
    ) {
        return mc.player!=null
            && !mc.player.onGround()
            && mc.player.getDeltaMovement().y<0
            && mc.player.fallDistance
                >=StellarConfig.fallHeight;
    }

    private static void start(
        Minecraft mc,
        int id
    ) {
        if (running!=-1 ||
            mc.player==null ||
            mc.level==null ||
            mc.screen!=null) {

            return;
        }

        if (!mc.player.isAlive() ||
            mc.player.isSpectator() ||
            mc.player.isUsingItem()) {

            return;
        }

        int first=-1;
        int second=-1;

        LivingEntity hit=target(mc);

        if (id==0) {
            if (StellarConfig.fallCheck &&
                !falling(mc)) {

                message("Недостаточная высота падения");
                return;
            }

            if (hit==null) {
                message("Нет цели под прицелом");
                return;
            }

            first=find(mc,0);

            if (first<0) {
                message("Булава не найдена");
                return;
            }
        }

        if (id==1) {
            first=find(mc,1);

            if (first<0) {
                message("Копьё не найдено");
                return;
            }

            if (StellarConfig.spearMode==1) {
                second=find(mc,0);

                if (second<0) {
                    message("Булава не найдена");
                    return;
                }
            }
        }

        if (id==2) {
            if (hit==null ||
                !hit.isBlocking()) {

                message("Цель не блокирует удар");
                return;
            }

            first=find(mc,2);
            second=find(mc,0);

            if (first<0) {
                message("Топор не найден");
                return;
            }

            if (second<0) {
                message("Булава не найдена");
                return;
            }
        }

        if (first<0) return;

        owner=mc.player;
        world=mc.level;

        originalSlot=mc.player
            .getInventory()
            .getSelectedSlot();

        running=id;

        firstSlot=first;
        secondSlot=second;

        lockedTarget=hit;

        stage=0;
        wait=1;

        select(mc,firstSlot);

        message(
            StellarConfig.NAMES[id]
            +" активирован"
        );
    }

    private static void attack(
        Minecraft mc
    ) {
        ((MinecraftInvoker)(Object)mc)
            .nova$startAttack();
    }

    private static void advance(
        Minecraft mc
    ) {
        if (running<0) return;

        if (mc.player==null ||
            mc.level==null ||
            mc.player!=owner ||
            mc.level!=world) {

            reset();
            return;
        }

        if (!mc.player.isAlive() ||
            mc.player.isSpectator() ||
            mc.screen!=null ||
            mc.isPaused() ||
            !StellarConfig.active[running]) {

            finish(mc,"Макрос остановлен");
            return;
        }

        if (mc.player.getInventory()
            .getSelectedSlot()!=selectedSlot) {

            reset();
            message("Ручная смена предмета");
            return;
        }

        if (wait>0) {
            wait--;
            return;
        }

        if (stage==0) {
            if (running==0 &&
                StellarConfig.fallCheck &&
                !falling(mc)) {

                finish(mc,"Падение завершено");
                return;
            }

            if (running!=1 &&
                target(mc)!=lockedTarget) {

                finish(mc,"Цель потеряна");
                return;
            }

            if (running==2 &&
                !lockedTarget.isBlocking()) {

                finish(mc,"Щит уже опущен");
                return;
            }

            int type=running==0
                ? 0
                : running==1 ? 1 : 2;

            if (find(mc,type)!=firstSlot) {
                finish(mc,"Предмет изменён");
                return;
            }

            attack(mc);

            stage=1;
            wait=StellarConfig.delay[running]-1;

            return;
        }

        if (stage==1) {
            if (secondSlot<0) {
                finish(
                    mc,
                    StellarConfig.NAMES[running]
                    +" завершён"
                );
                return;
            }

            if (find(mc,0)!=secondSlot) {
                finish(mc,"Булава недоступна");
                return;
            }

            select(mc,secondSlot);

            stage=2;
            wait=1;

            return;
        }

        if (stage==2) {
            LivingEntity hit=target(mc);

            if (hit==null ||
                (lockedTarget!=null &&
                    hit!=lockedTarget)) {

                finish(mc,"Нет цели для булавы");
                return;
            }

            if (running==2 &&
                hit.isBlocking()) {

                finish(mc,"Щит остался активным");
                return;
            }

            if (find(mc,0)!=secondSlot) {
                finish(mc,"Булава недоступна");
                return;
            }

            attack(mc);

            stage=3;
            wait=1;

            return;
        }

        finish(
            mc,
            StellarConfig.NAMES[running]
            +" завершён"
        );
    }

    public static void tick(Minecraft mc) {
        if (mc.player==null ||
            mc.level==null) {

            reset();

            for (int i=0;i<3;i++) {
                previous[i]=false;
            }

            return;
        }

        boolean busy=running>=0;

        if (busy) {
            advance(mc);
        }

        for (int i=0;i<3;i++) {
            int key=StellarConfig.keys[i];

            boolean down=
                key>=32 &&
                key<=GLFW.GLFW_KEY_LAST &&
                GLFW.glfwGetKey(
                    mc.getWindow().handle(),
                    key
                )==GLFW.GLFW_PRESS;

            if (down &&
                !previous[i] &&
                !busy &&
                running<0 &&
                StellarConfig.active[i] &&
                mc.screen==null &&
                !mc.isPaused()) {

                start(mc,i);
            }

            previous[i]=down;
        }
    }
}
''')

# ============================================================
# CUSTOM WALLPAPER SYSTEM
# ============================================================

stellar_save("NovaWallpaper.java", r'''
package dev.nova;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Locale;

import com.mojang.blaze3d.platform.NativeImage;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;

public final class NovaWallpaper {

    private static final Identifier ID =
        Identifier.fromNamespaceAndPath(
            "novavisuals",
            "custom_wallpaper"
        );

    public static final ArrayList<Path> files =
        new ArrayList<>();

    private static DynamicTexture texture;

    private static int imageWidth=1;
    private static int imageHeight=1;

    private static boolean loaded=false;

    public static String message="";

    public static void scan() {
        files.clear();

        try {
            Files.createDirectories(
                StellarConfig.WALLPAPERS
            );

            try (var stream=Files.list(
                StellarConfig.WALLPAPERS
            )) {
                stream
                    .filter(p ->
                        Files.isRegularFile(p)
                        && !Files.isSymbolicLink(p)
                    )
                    .filter(p ->
                        p.getFileName()
                            .toString()
                            .toLowerCase(Locale.ROOT)
                            .endsWith(".png")
                    )
                    .sorted()
                    .limit(64)
                    .forEach(files::add);
            }

        } catch (Exception e) {
            message="Ошибка чтения папки";
        }
    }

    public static void reload() {
        scan();

        Minecraft mc=Minecraft.getInstance();

        if (texture!=null) {
            mc.getTextureManager().release(ID);
            texture=null;
        }

        loaded=true;

        if (files.isEmpty()) {
            message="Нет PNG в папке wallpapers";
            return;
        }

        Path selected=null;

        for (Path path:files) {
            if (path.getFileName().toString()
                .equals(StellarConfig.wallpaper)) {

                selected=path;
                break;
            }
        }

        if (selected==null) {
            selected=files.get(0);
        }

        StellarConfig.wallpaper=
            selected.getFileName().toString();

        NativeImage image=null;

        try {
            if (Files.size(selected)>
                24L*1024L*1024L) {

                message="PNG больше 24 МБ";
                return;
            }

            try (var header=
                new java.io.DataInputStream(
                    Files.newInputStream(selected)
                )) {

                if (header.readLong()
                    !=0x89504E470D0A1A0AL) {

                    message="Неверный PNG";
                    return;
                }

                header.readInt();

                if (header.readInt()!=0x49484452) {
                    message="Ошибка заголовка PNG";
                    return;
                }

                int iw=header.readInt();
                int ih=header.readInt();

                if (iw<=0 || ih<=0 ||
                    iw>8192 || ih>8192 ||
                    (long)iw*ih>16777216L) {

                    message="Слишком большое изображение";
                    return;
                }
            }

            try (var input=
                Files.newInputStream(selected)) {

                image=NativeImage.read(input);
            }

            imageWidth=image.getWidth();
            imageHeight=image.getHeight();

            texture=new DynamicTexture(
                () -> "NOVA Wallpaper",
                image
            );

            image=null;

            mc.getTextureManager().register(
                ID,texture
            );

            message="Обои загружены";

            StellarConfig.save();

        } catch (Exception e) {
            if (image!=null) {
                image.close();
            }

            if (texture!=null) {
                texture.close();
                texture=null;
            }

            message="Ошибка загрузки PNG";

            System.err.println(
                "[NOVA] Wallpaper: "+e
            );
        }
    }

    public static void cycle(int direction) {
        scan();

        if (files.isEmpty()) {
            message="Добавь PNG в wallpapers";
            return;
        }

        int index=-1;

        for (int i=0;i<files.size();i++) {
            if (files.get(i)
                .getFileName().toString()
                .equals(StellarConfig.wallpaper)) {

                index=i;
            }
        }

        index=Math.floorMod(
            index+direction,
            files.size()
        );

        StellarConfig.wallpaper=
            files.get(index)
                .getFileName()
                .toString();

        StellarConfig.wallpaperEnabled=true;

        reload();
        StellarConfig.save();
    }

    public static void draw(
        GuiGraphics g,
        int width,
        int height
    ) {
        if (!StellarConfig.wallpaperEnabled) {
            g.fill(
                0,0,width,height,
                0x9C030409
            );

            return;
        }

        if (!loaded) {
            reload();
        }

        if (texture==null) {
            g.fill(
                0,0,width,height,
                0x9C030409
            );

            return;
        }

        double scale=Math.max(
            width/(double)imageWidth,
            height/(double)imageHeight
        );

        int w=(int)Math.ceil(imageWidth*scale);
        int h=(int)Math.ceil(imageHeight*scale);

        int x=(width-w)/2;
        int y=(height-h)/2;

        g.blit(
            RenderPipelines.GUI_TEXTURED,
            ID,
            x,y,
            0.0f,0.0f,
            w,h,
            imageWidth,imageHeight,
            imageWidth,imageHeight
        );

        int alpha=(int)(
            StellarConfig.darkness*2.55
        );

        g.fill(
            0,0,width,height,
            (alpha<<24)|0x05060A
        );
    }
}
''')

# ============================================================
# STELLAR CONTROL SCREEN
# ============================================================

stellar_save("StellarScreen.java", r'''
package dev.nova;

import org.lwjgl.glfw.GLFW;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.network.chat.Component;

import static dev.nova.NovaConfig.*;
import static dev.nova.NovaRender.*;

public final class StellarScreen extends Screen {

    private final Screen parent;

    private int tab=0;
    private int selected=-1;
    private int binding=-1;

    private static final int WHITE=0xFFF6F6FF;
    private static final int MUTED=0xFF9C9CAE;

    public StellarScreen(Screen parent) {
        super(Component.literal("NOVA STELLAR"));

        this.parent=parent;

        NovaWallpaper.scan();
    }

    private int left() {
        return width/2-157;
    }

    private int top() {
        return height/2-113;
    }

    private boolean hit(
        double mx,double my,
        int x,int y,
        int w,int h
    ) {
        return mx>=x && mx<x+w &&
            my>=y && my<y+h;
    }

    private void button(
        GuiGraphics g,
        int x,int y,int w,
        String label,
        boolean active
    ) {
        int c=ui(0);

        rounded(
            g,x,y,w,19,5,
            active
                ? alpha(c,215)
                : 0xFF242531
        );

        text(
            g,
            fit(label,w-6),
            x+(w-NovaRender.width(
                fit(label,w-6)
            ))/2,
            y+6,
            active ? contrast(c) : WHITE
        );
    }

    private String keyName(int key) {
        if (key<0) return "Не задана";

        String name=GLFW.glfwGetKeyName(
            key,0
        );

        if (name!=null) {
            return name.toUpperCase(
                java.util.Locale.ROOT
            );
        }

        if (key>=GLFW.GLFW_KEY_F1 &&
            key<=GLFW.GLFW_KEY_F12) {

            return "F"+(
                key-GLFW.GLFW_KEY_F1+1
            );
        }

        return "KEY "+key;
    }

    @Override
    public void render(
        GuiGraphics g,
        int mx,int my,
        float delta
    ) {
        int x=left();
        int y=top();

        int c=ui(0);

        NovaWallpaper.draw(
            g,width,height
        );

        glow(g,x,y,314,226,c);

        rounded(
            g,x-1,y-1,
            316,228,11,
            alpha(c,85)
        );

        rounded(
            g,x,y,
            314,226,10,
            0xF5090A10
        );

        rounded(
            g,x+5,y+5,
            87,216,8,
            0xFF10111A
        );

        logo(
            g,x+19,y+18,c
        );

        text(
            g,"NOVA",
            x+32,y+10,WHITE
        );

        text(
            g,"STELLAR",
            x+32,y+21,c
        );

        button(
            g,x+9,y+43,
            79,"Макросы",tab==0
        );

        button(
            g,x+9,y+67,
            79,"Обои",tab==1
        );

        button(
            g,x+9,y+91,
            79,"Параметры",tab==2
        );

        button(
            g,x+9,y+194,
            79,"Назад",false
        );

        text(
            g,
            tab==0
                ? "Управление макросами"
                : tab==1
                ? "Обои меню"
                : "Дополнительно",
            x+103,y+14,WHITE
        );

        g.fill(
            x+101,y+31,
            x+304,y+32,
            0x32FFFFFF
        );

        rounded(
            g,x+101,y+30,
            34,2,1,c
        );

        if (tab==0) {
            if (selected>=0) {
                renderMacro(g,x,y);
            } else {
                renderList(g,x,y,mx,my);
            }
        }

        if (tab==1) {
            renderWallpaper(g,x,y);
        }

        if (tab==2) {
            renderSettings(g,x,y);
        }
    }

    private void renderList(
        GuiGraphics g,
        int x,int y,
        int mx,int my
    ) {
        String[] descriptions={
            "Переключение на булаву",
            "Выпад или копьё + булава",
            "Топор и последующий удар"
        };

        for (int i=0;i<3;i++) {
            int by=y+42+i*48;

            boolean over=hit(
                mx,my,x+101,by,203,42
            );

            boolean active=
                StellarConfig.active[i];

            celestialCard(
                g,x+101,by,
                203,42,
                ui(0),active,
                over ? 1 : 0
            );

            text(
                g,StellarConfig.NAMES[i],
                x+110,by+6,
                active ? ui(0) : WHITE
            );

            text(
                g,descriptions[i],
                x+110,by+18,MUTED
            );

            text(
                g,
                "Клавиша: "+keyName(
                    StellarConfig.keys[i]
                ),
                x+110,by+30,
                0xFFB3A2EA
            );

            toggle(
                g,x+275,by+6,
                active ? 1 : 0,
                ui(0)
            );
        }

        text(
            g,
            "ЛКМ: включить   ПКМ: настройки",
            x+102,y+190,MUTED
        );

        text(
            g,
            "СКМ: назначить клавишу",
            x+102,y+204,MUTED
        );

        if (binding>=0) {
            panel(
                g,x+102,y+95,
                201,44
            );

            text(
                g,"Нажми нужную клавишу",
                x+112,y+105,ui(0)
            );

            text(
                g,"Delete: убрать  Esc: отмена",
                x+112,y+121,MUTED
            );
        }
    }

    private void renderMacro(
        GuiGraphics g,
        int x,int y
    ) {
        int id=selected;

        panel(
            g,x+101,y+40,
            203,175
        );

        text(
            g,StellarConfig.NAMES[id],
            x+110,y+49,ui(0)
        );

        button(
            g,x+253,y+44,
            42,"Назад",false
        );

        text(
            g,"Клавиша",
            x+110,y+75,WHITE
        );

        button(
            g,x+200,y+69,
            95,
            binding==id
                ? "Нажми кнопку"
                : keyName(
                    StellarConfig.keys[id]
                ),
            binding==id
        );

        text(
            g,
            "Задержка: "
                +(StellarConfig.delay[id]*50)
                +" мс",
            x+110,y+96,
            WHITE
        );

        bar(
            g,x+111,y+109,
            181,
            (StellarConfig.delay[id]-1)/9.0,
            ui(0)
        );

        text(
            g,"Вернуть предмет",
            x+110,y+124,WHITE
        );

        toggle(
            g,x+273,y+122,
            StellarConfig.restore[id] ? 1 : 0,
            ui(0)
        );

        if (id==0) {
            text(
                g,"Проверка падения",
                x+110,y+143,WHITE
            );

            toggle(
                g,x+273,y+141,
                StellarConfig.fallCheck ? 1 : 0,
                ui(0)
            );

            text(
                g,
                "Высота: "
                    +StellarConfig.fallHeight
                    +" блок.",
                x+110,y+161,WHITE
            );

            bar(
                g,x+111,y+175,
                181,
                (StellarConfig.fallHeight-1)/19.0,
                ui(0)
            );
        }

        if (id==1) {
            text(
                g,"Режим атаки",
                x+110,y+146,MUTED
            );

            button(
                g,x+110,y+160,
                183,
                StellarConfig.spearMode==0
                    ? "Выпад"
                    : "Копьё + Булава",
                true
            );
        }

        if (id==2) {
            text(
                g,"Топор > Булава",
                x+110,y+147,
                ui(0)
            );

            text(
                g,"Требуется блокирующая цель",
                x+110,y+165,MUTED
            );
        }

        text(
            g,"Предметы должны быть в хотбаре",
            x+108,y+196,
            MUTED
        );
    }

    private void renderWallpaper(
        GuiGraphics g,
        int x,int y
    ) {
        panel(
            g,x+101,y+41,
            203,171
        );

        text(
            g,"Использовать обои",
            x+110,y+52,WHITE
        );

        toggle(
            g,x+273,y+50,
            StellarConfig.wallpaperEnabled
                ? 1 : 0,
            ui(0)
        );

        String file=StellarConfig.wallpaper.isEmpty()
            ? "Картинка не выбрана"
            : StellarConfig.wallpaper;

        text(
            g,
            fit(file,180),
            x+110,y+75,ui(0)
        );

        button(
            g,x+110,y+91,
            87,"Предыдущая",false
        );

        button(
            g,x+205,y+91,
            88,"Следующая",false
        );

        text(
            g,
            "Затемнение: "
                +StellarConfig.darkness+"%",
            x+110,y+120,WHITE
        );

        bar(
            g,x+111,y+134,
            181,
            StellarConfig.darkness/100.0,
            ui(0)
        );

        button(
            g,x+110,y+147,
            183,"Обновить изображения",true
        );

        text(
            g,
            "config/NOVA/wallpapers",
            x+110,y+174,MUTED
        );

        text(
            g,
            fit(NovaWallpaper.message,180),
            x+110,y+192,
            ui(0)
        );
    }

    private void renderSettings(
        GuiGraphics g,
        int x,int y
    ) {
        panel(
            g,x+101,y+42,
            203,153
        );

        text(
            g,"Статус макросов",
            x+110,y+54,WHITE
        );

        toggle(
            g,x+273,y+52,
            StellarConfig.macroStatus
                ? 1 : 0,
            ui(0)
        );

        button(
            g,x+110,y+80,
            183,"Выключить все макросы",
            false
        );

        button(
            g,x+110,y+105,
            183,"Удалить все привязки",
            false
        );

        button(
            g,x+110,y+130,
            183,"Сохранить настройки",
            true
        );

        text(
            g,"NOVA Visuals 0.9.0",
            x+110,y+162,ui(0)
        );

        text(
            g,"STELLAR EDITION",
            x+110,y+177,
            MUTED
        );
    }

    private int slider(
        double mx,
        int x,
        int min,
        int max
    ) {
        double t=Math.max(
            0,
            Math.min(1,(mx-x)/181.0)
        );

        return (int)Math.round(
            min+t*(max-min)
        );
    }

    @Override
    public boolean mouseClicked(
        MouseButtonEvent event,
        boolean doubleClick
    ) {
        double mx=event.x();
        double my=event.y();

        int mb=event.button();

        int x=left();
        int y=top();

        if (binding>=0) return true;

        for (int i=0;i<3;i++) {
            if (hit(
                mx,my,
                x+9,y+43+i*24,
                79,19
            )) {
                tab=i;
                selected=-1;
                return true;
            }
        }

        if (hit(
            mx,my,x+9,y+194,79,19
        )) {
            onClose();
            return true;
        }

        if (tab==0) {
            if (selected<0) {
                for (int i=0;i<3;i++) {
                    if (hit(
                        mx,my,
                        x+101,y+42+i*48,
                        203,42
                    )) {
                        if (mb==0) {
                            StellarConfig.active[i]=
                                !StellarConfig.active[i];
                        }

                        if (mb==1) {
                            selected=i;
                        }

                        if (mb==2) {
                            binding=i;
                        }

                        StellarConfig.save();
                        return true;
                    }
                }
            } else {
                int id=selected;

                if (hit(
                    mx,my,x+253,y+44,42,19
                )) {
                    selected=-1;
                    return true;
                }

                if (hit(
                    mx,my,x+200,y+69,95,19
                )) {
                    binding=id;
                    return true;
                }

                if (hit(
                    mx,my,x+107,y+103,190,16
                )) {
                    StellarConfig.delay[id]=slider(
                        mx,x+111,1,10
                    );
                }

                if (hit(
                    mx,my,x+108,y+118,188,19
                )) {
                    StellarConfig.restore[id]=
                        !StellarConfig.restore[id];
                }

                if (id==0) {
                    if (hit(
                        mx,my,x+108,y+138,188,18
                    )) {
                        StellarConfig.fallCheck=
                            !StellarConfig.fallCheck;
                    }

                    if (hit(
                        mx,my,x+107,y+169,190,16
                    )) {
                        StellarConfig.fallHeight=slider(
                            mx,x+111,1,20
                        );
                    }
                }

                if (id==1 &&
                    hit(
                        mx,my,x+110,y+160,183,19
                    )) {

                    StellarConfig.spearMode=
                        1-StellarConfig.spearMode;
                }

                StellarConfig.save();
            }
        }

        if (tab==1) {
            if (hit(
                mx,my,x+108,y+46,190,20
            )) {
                StellarConfig.wallpaperEnabled=
                    !StellarConfig.wallpaperEnabled;

                if (StellarConfig.wallpaperEnabled) {
                    NovaWallpaper.reload();
                }
            }

            if (hit(
                mx,my,x+110,y+91,87,19
            )) {
                NovaWallpaper.cycle(-1);
            }

            if (hit(
                mx,my,x+205,y+91,88,19
            )) {
                NovaWallpaper.cycle(1);
            }

            if (hit(
                mx,my,x+107,y+128,190,16
            )) {
                StellarConfig.darkness=slider(
                    mx,x+111,0,100
                );
            }

            if (hit(
                mx,my,x+110,y+147,183,19
            )) {
                NovaWallpaper.reload();
            }

            StellarConfig.save();
        }

        if (tab==2) {
            if (hit(
                mx,my,x+108,y+48,190,19
            )) {
                StellarConfig.macroStatus=
                    !StellarConfig.macroStatus;
            }

            if (hit(
                mx,my,x+110,y+80,183,19
            )) {
                for (int i=0;i<3;i++) {
                    StellarConfig.active[i]=false;
                }
            }

            if (hit(
                mx,my,x+110,y+105,183,19
            )) {
                for (int i=0;i<3;i++) {
                    StellarConfig.keys[i]=-1;
                }
            }

            StellarConfig.save();
        }

        return true;
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        int key=event.key();

        if (binding>=0) {
            if (key==GLFW.GLFW_KEY_ESCAPE) {
                binding=-1;
                return true;
            }

            if (key==GLFW.GLFW_KEY_DELETE ||
                key==GLFW.GLFW_KEY_BACKSPACE) {

                StellarConfig.keys[binding]=-1;
                binding=-1;

                StellarConfig.save();
                return true;
            }

            if (key>=32 &&
                key!=GLFW.GLFW_KEY_RIGHT_SHIFT) {

                for (int i=0;i<3;i++) {
                    if (StellarConfig.keys[i]==key) {
                        StellarConfig.keys[i]=-1;
                    }
                }

                StellarConfig.keys[binding]=key;

                binding=-1;

                StellarConfig.save();
            }

            return true;
        }

        if (key==GLFW.GLFW_KEY_ESCAPE &&
            selected>=0) {

            selected=-1;
            return true;
        }

        return super.keyPressed(event);
    }

    @Override
    public void onClose() {
        StellarConfig.save();

        if (minecraft!=null) {
            minecraft.setScreen(parent);
        }
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
''')

# ============================================================
# CONNECT NEW SYSTEMS TO NOVA
# ============================================================

client = stellar_read("NovaClient.java")

client = stellar_replace(
    client,
    "NovaConfig.load();",
    r'''NovaConfig.load();

        StellarConfig.load();''',
    "load settings"
)

client = stellar_replace(
    client,
    "private void tick(Minecraft mc) {",
    r'''private void tick(Minecraft mc) {

        NovaMacros.tick(mc);''',
    "macro tick"
)

client = stellar_replace(
    client,
    "if (mc.screen instanceof NovaScreen) {",
    r'''if (mc.screen instanceof StellarScreen) {
                StellarConfig.save();
                mc.setScreen(null);
            } else if (mc.screen instanceof NovaScreen) {''',
    "control screen closing"
)

client = client.replace(
    "CELESTIAL 0.8.0",
    "STELLAR 0.9.0"
)

stellar_save("NovaClient.java", client)

# ============================================================
# MAIN MENU CHANGES
# ============================================================

screen = stellar_read("NovaScreen.java")

screen = screen.replace(
    '"CELESTIAL"',
    '"STELLAR"'
)

screen = stellar_replace(
    screen,
    "g.fill(0,0,width,height,0x9C030409);",
    "NovaWallpaper.draw(g,width,height);",
    "wallpaper background"
)

screen = stellar_replace(
    screen,
    "// Main area",
    r'''
        if (selected<0 && editor<0) {
            boolean overTools=inside(
                mx,my,
                x+205,y+7,
                99,19
            );

            rounded(
                g,x+205,y+7,
                99,19,5,
                alpha(
                    accent,
                    overTools ? 55 : 25
                )
            );

            text(
                g,
                "Макросы / Обои",
                x+212,y+13,
                accent
            );
        }

        // Main area
''',
    "stellar button"
)

old_counter_start = screen.index(
    "int count=0;",
    screen.index("// Main area")
)

old_counter_end = screen.index(
    "g.fill(",
    old_counter_start
)

screen = (
    screen[:old_counter_start]
    + r'''
            // STELLAR control button replaces module counter.
        }

        '''
    + screen[old_counter_end:]
)

screen = stellar_replace(
    screen,
    "int mb=event.button();",
    r'''int mb=event.button();

        if (selected<0 &&
            editor<0 &&
            inside(
                mx,my,
                left()+205,
                top()+7,
                99,19
            )) {

            if (minecraft!=null) {
                minecraft.setScreen(
                    new StellarScreen(this)
                );
            }

            return true;
        }''',
    "stellar button click"
)

screen = screen.replace(
    '"CELESTIAL  /  Правый Shift"',
    '"STELLAR  /  Правый Shift"'
)

screen = screen.replace(
    '0x090A10',
    '0x080912'
)

screen = screen.replace(
    '0xD20E0F18',
    '0xC90D0E18'
)

stellar_save("NovaScreen.java", screen)

# ============================================================
# MACRO HUD NOTIFICATIONS
# ============================================================

hud = stellar_read("NovaHud.java")

hud = stellar_replace(
    hud,
    "mc.screen instanceof NovaScreen)",
    r'''(mc.screen instanceof NovaScreen ||
             mc.screen instanceof StellarScreen))''',
    "hide hud inside stellar screen"
)

hud = stellar_replace(
    hud,
    "// Notifications",
    r'''
        String macroMessage=NovaMacros.status();

        if (!macroMessage.isEmpty()) {
            int macroWidth=width(macroMessage)+22;

            int macroX=cx-macroWidth/2;

            panel(
                g,macroX,54,
                macroWidth,20
            );

            rounded(
                g,macroX+4,59,
                2,10,1,
                ui(0)
            );

            text(
                g,macroMessage,
                macroX+11,60,
                ui(0)
            );
        }

        // Notifications''',
    "macro notifications"
)

stellar_save("NovaHud.java", hud)

# ============================================================
# VALIDATE SOURCES
# ============================================================

for file in sorted(sjava.rglob("*.java")):
    source = file.read_text(encoding="utf-8")

    if not source.strip():
        raise RuntimeError(
            "Empty source: " + str(file)
        )

    if source.count("{") != source.count("}"):
        raise RuntimeError(
            "Unbalanced Java braces: " + str(file)
        )

    print(
        "[STELLAR]",
        file.name,
        len(source.splitlines()),
        "lines"
    )

print("========================================")
print("NOVA VISUALS 0.9.0 STELLAR")
print("Minecraft 1.21.11 Fabric")
print("Custom PNG wallpaper system")
print("MaceSwap / SpearSwap / ShieldBreak")
print("Macro configuration and key bindings")
print("Persistent STELLAR settings")
print("Source generation complete")
print("Ready for Gradle compilation")
print("========================================")


# ============================================================
# NOVA VISUALS 0.9.5 ECLIPSE
# Requires NOVA 0.9.0 STELLAR
# Minecraft 1.21.11 Fabric
# ============================================================

from pathlib import Path
import json

print("[ECLIPSE] Installing NOVA 0.9.5")

eroot = Path("NOVA-Visuals")
ejava = eroot / "src/main/java/dev/nova"


def e_read(name):
    return (ejava / name).read_text(encoding="utf-8")


def e_save(name, source):
    (ejava / name).write_text(
        source.strip() + "\n",
        encoding="utf-8"
    )


def e_replace(source, old, new, label):
    if old not in source:
        raise RuntimeError(
            "[ECLIPSE] Missing marker: " + label
        )

    return source.replace(old, new, 1)


def e_section(source, start, end, replacement):
    a = source.index(start)
    b = source.index(end, a + len(start))

    return source[:a] + replacement + source[b:]


def e_append(source, extra):
    pos = source.rfind("}")

    if pos < 0:
        raise RuntimeError("Missing Java closing brace")

    return source[:pos] + "\n" + extra + "\n}\n"


# ============================================================
# VERSION
# ============================================================

epath = eroot / "src/main/resources/fabric.mod.json"

emeta = json.loads(
    epath.read_text(encoding="utf-8")
)

emeta["version"] = "0.9.5"

emeta["description"] = (
    "ECLIPSE - Redesigned interface and spear controls"
)

epath.write_text(
    json.dumps(
        emeta,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

config = e_read("NovaConfig.java")

config = config.replace(
    'VERSION = "0.9.0"',
    'VERSION = "0.9.5"'
)

e_save("NovaConfig.java", config)

# ============================================================
# SPEAR SETTINGS
# ============================================================

settings = e_read("StellarConfig.java")

settings = e_replace(
    settings,
    "public static int spearMode=0;",
    r'''
    public static int spearMode=1;

    public static int spearHold=15;

    public static boolean spearReady=true;
''',
    "spear settings"
)

settings = e_section(
    settings,
    "spearMode=number(",
    "fallHeight=number(",
    r'''
            if (p.containsKey("spearMode095")) {
                spearMode=number(
                    p,"spearMode095",1,0,2
                );
            } else {
                spearMode=1;
            }

            spearHold=number(
                p,"spearHold",15,3,60
            );

            spearReady=Boolean.parseBoolean(
                p.getProperty(
                    "spearReady","true"
                )
            );

            '''
)

settings = e_replace(
    settings,
    'p.setProperty(\n                "spearMode",""+spearMode\n            );',
    r'''
            p.setProperty(
                "spearMode095",""+spearMode
            );

            p.setProperty(
                "spearHold",""+spearHold
            );

            p.setProperty(
                "spearReady",""+spearReady
            );
''',
    "save spear controls"
)

e_save("StellarConfig.java", settings)

# ============================================================
# SPEAR CONTROLLER
# ============================================================

e_save("NovaSpear.java", r'''
package dev.nova;

import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.EntityHitResult;

import dev.nova.mixin.MinecraftInvoker;

public final class NovaSpear {

    private enum Stage {
        IDLE,
        EQUIP,
        READY,
        HOLD,
        RELEASE,
        MACE,
        ATTACK,
        FINISH
    }

    private static Stage stage=Stage.IDLE;

    private static int original=-1;
    private static int spear=-1;
    private static int mace=-1;
    private static int expected=-1;

    private static int wait=0;
    private static int held=0;
    private static int timeout=0;

    private static int actionMode=0;

    private static Object owner;
    private static Object world;

    private static boolean controlsUse=false;

    private static String status="";
    private static long statusTime;

    public static boolean busy() {
        return stage!=Stage.IDLE;
    }

    public static String status() {
        if (!StellarConfig.macroStatus) {
            return "";
        }

        if (busy()) {
            return status;
        }

        if (System.currentTimeMillis()-statusTime>1800) {
            return "";
        }

        return status;
    }

    private static void message(String text) {
        status=text;
        statusTime=System.currentTimeMillis();
    }

    private static boolean isSpear(
        Minecraft mc,
        int slot
    ) {
        if (mc.player==null ||
            slot<0 || slot>8) {

            return false;
        }

        var stack=mc.player
            .getInventory()
            .getItem(slot);

        if (stack.isEmpty()) {
            return false;
        }

        String id=BuiltInRegistries.ITEM
            .getKey(stack.getItem())
            .getPath();

        return id.endsWith("_spear")
            || id.equals("spear");
    }

    private static int findSpear(Minecraft mc) {
        for (int i=0;i<9;i++) {
            if (isSpear(mc,i)) {
                return i;
            }
        }

        return -1;
    }

    private static int findMace(Minecraft mc) {
        if (mc.player==null) return -1;

        for (int i=0;i<9;i++) {
            if (mc.player.getInventory()
                .getItem(i)
                .is(Items.MACE)) {

                return i;
            }
        }

        return -1;
    }

    private static void select(
        Minecraft mc,
        int slot
    ) {
        if (mc.player==null ||
            slot<0 || slot>8) {

            return;
        }

        mc.player.getInventory()
            .setSelectedSlot(slot);

        expected=slot;
    }

    private static void stopUse(
        Minecraft mc
    ) {
        if (!controlsUse) return;

        controlsUse=false;

        mc.options.keyUse.setDown(false);

        if (mc.player!=null &&
            mc.player==owner &&
            mc.level==world &&
            mc.gameMode!=null &&
            mc.player.isUsingItem() &&
            mc.player.getUsedItemHand()
                ==InteractionHand.MAIN_HAND) {

            mc.gameMode.releaseUsingItem(
                mc.player
            );
        }
    }

    private static void reset() {
        stage=Stage.IDLE;

        original=-1;
        spear=-1;
        mace=-1;
        expected=-1;

        wait=0;
        held=0;
        timeout=0;

        owner=null;
        world=null;

        controlsUse=false;
    }

    private static void finish(
        Minecraft mc,
        boolean restore,
        String result
    ) {
        stopUse(mc);

        if (restore &&
            mc.player!=null &&
            mc.player==owner &&
            mc.level==world &&
            original>=0 &&
            mc.player.getInventory()
                .getSelectedSlot()==expected) {

            select(mc,original);
        }

        reset();

        if (result!=null) {
            message(result);
        }
    }

    public static void cancel(
        Minecraft mc
    ) {
        if (!busy()) return;

        finish(
            mc,
            true,
            "SpearSwap остановлен"
        );
    }

    public static void start(
        Minecraft mc
    ) {
        if (busy() ||
            mc.player==null ||
            mc.level==null ||
            mc.gameMode==null ||
            mc.screen!=null ||
            mc.isPaused()) {

            return;
        }

        if (!mc.player.isAlive() ||
            mc.player.isSpectator() ||
            mc.player.isUsingItem() ||
            mc.options.keyUse.isDown()) {

            message("Освободи руку и ПКМ");
            return;
        }

        int foundSpear=findSpear(mc);

        if (foundSpear<0) {
            message("Нет копья в хотбаре");
            return;
        }

        int foundMace=findMace(mc);

        actionMode=StellarConfig.spearMode;

        if (actionMode!=0 && foundMace<0) {
            message("Нет булавы в хотбаре");
            return;
        }

        owner=mc.player;
        world=mc.level;

        original=mc.player
            .getInventory()
            .getSelectedSlot();

        spear=foundSpear;
        mace=foundMace;

        select(mc,spear);

        stage=Stage.EQUIP;

        wait=2;
        timeout=0;
        held=0;

        message("Копьё выбрано");
    }

    public static void tick(
        Minecraft mc
    ) {
        if (!busy()) return;

        if (mc.player==null ||
            mc.level==null ||
            mc.gameMode==null ||
            mc.player!=owner ||
            mc.level!=world) {

            stopUse(mc);
            reset();
            return;
        }

        if (!mc.player.isAlive() ||
            mc.player.isSpectator() ||
            mc.screen!=null ||
            mc.isPaused() ||
            !StellarConfig.active[1]) {

            cancel(mc);
            return;
        }

        if (mc.player.getInventory()
            .getSelectedSlot()!=expected) {

            finish(
                mc,false,
                "Ручная смена предмета"
            );

            return;
        }

        timeout++;

        if (timeout>160) {
            finish(
                mc,true,
                "Превышено время ожидания"
            );

            return;
        }

        if (wait>0) {
            wait--;
            return;
        }

        switch (stage) {

            case EQUIP -> {
                if (!isSpear(mc,spear)) {
                    finish(
                        mc,true,
                        "Копьё недоступно"
                    );
                    return;
                }

                if (actionMode==1) {
                    if (mc.options.keyUse.isDown()) {
                        finish(
                            mc,true,
                            "Отпусти ПКМ"
                        );
                        return;
                    }

                    controlsUse=true;

                    mc.options.keyUse.setDown(true);

                    mc.gameMode.useItem(
                        mc.player,
                        InteractionHand.MAIN_HAND
                    );

                    if (!mc.player.isUsingItem()) {
                        finish(
                            mc,true,
                            "Копьё не начало использование"
                        );
                        return;
                    }

                    stage=Stage.HOLD;

                    held=0;

                    message("Использование копья");

                } else {
                    stage=Stage.READY;

                    message("Подготовка выпада");
                }
            }

            case READY -> {
                if (!isSpear(mc,spear)) {
                    finish(
                        mc,true,
                        "Копьё потеряно"
                    );
                    return;
                }

                if (StellarConfig.spearReady &&
                    mc.player.getAttackStrengthScale(
                        0.0f
                    )<0.99f) {

                    message(
                        "Восстановление атаки"
                    );

                    return;
                }

                ((MinecraftInvoker)(Object)mc)
                    .nova$startAttack();

                message("Атака копьём");

                wait=Math.max(
                    1,StellarConfig.delay[1]
                );

                stage=actionMode==0
                    ? Stage.FINISH
                    : Stage.MACE;
            }

            case HOLD -> {
                if (!isSpear(mc,spear) ||
                    !mc.player.isUsingItem() ||
                    mc.player.getUsedItemHand()
                        !=InteractionHand.MAIN_HAND) {

                    finish(
                        mc,true,
                        "Использование прервано"
                    );

                    return;
                }

                mc.options.keyUse.setDown(true);

                held++;

                int percent=Math.min(
                    100,
                    held*100/Math.max(
                        1,StellarConfig.spearHold
                    )
                );

                message(
                    "Копьё: "+percent+"%"
                );

                if (held>=StellarConfig.spearHold) {
                    stage=Stage.RELEASE;
                }
            }

            case RELEASE -> {
                stopUse(mc);

                message("Использование завершено");

                stage=Stage.MACE;
                wait=0;
            }

            case MACE -> {
                if (mace<0 ||
                    !mc.player.getInventory()
                        .getItem(mace)
                        .is(Items.MACE)) {

                    mace=findMace(mc);
                }

                if (mace<0) {
                    finish(
                        mc,true,
                        "Булава не найдена"
                    );

                    return;
                }

                select(mc,mace);

                if (actionMode==1) {
                    finish(
                        mc,false,
                        "Булава выбрана"
                    );

                    return;
                }

                message("Переключение на булаву");

                stage=Stage.ATTACK;
                wait=1;
            }

            case ATTACK -> {
                if (!mc.player.getInventory()
                    .getItem(expected)
                    .is(Items.MACE)) {

                    finish(
                        mc,true,
                        "Булава недоступна"
                    );

                    return;
                }

                if (mc.hitResult
                    instanceof EntityHitResult hit &&
                    hit.getEntity()
                    instanceof LivingEntity living &&
                    living.isAlive()) {

                    ((MinecraftInvoker)(Object)mc)
                        .nova$startAttack();

                    message("Атака булавой");
                } else {
                    message("Нет цели для булавы");
                }

                stage=Stage.FINISH;
                wait=2;
            }

            case FINISH -> {
                finish(
                    mc,
                    StellarConfig.restore[1],
                    "SpearSwap завершён"
                );
            }

            default -> {
                finish(mc,true,"Остановлено");
            }
        }
    }
}
''')

# ============================================================
# CONNECT SPEAR CONTROLLER
# ============================================================

macros = e_read("NovaMacros.java")

macros = e_replace(
    macros,
    "public static String status() {",
    r'''
    public static String status() {

        String spearMessage=NovaSpear.status();

        if (!spearMessage.isEmpty()) {
            return spearMessage;
        }
''',
    "spear status"
)

macros = e_replace(
    macros,
    "public static void tick(Minecraft mc) {",
    r'''
    public static void tick(Minecraft mc) {

        NovaSpear.tick(mc);
''',
    "spear tick"
)

macros = e_replace(
    macros,
    "boolean busy=running>=0;",
    "boolean busy=running>=0 || NovaSpear.busy();",
    "macro mutual exclusion"
)

macros = e_replace(
    macros,
    "start(mc,i);",
    r'''
                if (!NovaSpear.busy()) {
                    if (i==1) {
                        NovaSpear.start(mc);
                    } else {
                        start(mc,i);
                    }
                }
''',
    "spear activation"
)

e_save("NovaMacros.java", macros)

# ============================================================
# SPEAR SETTINGS SCREEN
# ============================================================

stellar = e_read("StellarScreen.java")

stellar = e_replace(
    stellar,
    "this.parent=parent;",
    r'''
        this.parent=parent;
''',
    "parent screen"
)

stellar = e_replace(
    stellar,
    "private int left() {",
    r'''
    public StellarScreen(Screen parent,int initialTab) {
        this(parent);

        tab=Math.max(
            0,Math.min(2,initialTab)
        );
    }

    private int left() {''',
    "direct tabs"
)

stellar = stellar.replace(
    '"STELLAR"',
    '"ECLIPSE"'
)

stellar = stellar.replace(
    '"NOVA Visuals 0.9.0"',
    '"NOVA Visuals 0.9.5"'
)

stellar = stellar.replace(
    '"STELLAR EDITION"',
    '"ECLIPSE EDITION"'
)

stellar = stellar.replace(
    '"Выпад или копьё + булава"',
    '"Использование копья и булава"'
)

stellar = e_replace(
    stellar,
    "int id=selected;",
    r'''
        int id=selected;

        if (id==1) {
            renderSpear(g,x,y);
            return;
        }
''',
    "spear settings render"
)

stellar = e_replace(
    stellar,
    "int id=selected;\n\n                if (hit(",
    r'''int id=selected;

                if (id==1) {
                    clickSpear(mx,my,x,y);
                    StellarConfig.save();
                    return true;
                }

                if (hit(''',
    "spear settings click"
)

stellar = e_append(stellar, r'''

    private String spearModeName() {
        return switch (StellarConfig.spearMode) {
            case 1 -> "ПКМ > Булава";
            case 2 -> "Выпад > Булава";
            default -> "Выпад";
        };
    }

    private void renderSpear(
        GuiGraphics g,
        int x,int y
    ) {
        panel(
            g,x+101,y+38,
            203,180
        );

        text(
            g,"SpearSwap",
            x+110,y+47,
            ui(0)
        );

        button(
            g,x+250,y+42,
            45,"Назад",false
        );

        text(
            g,"Клавиша",
            x+110,y+69,WHITE
        );

        button(
            g,x+196,y+63,
            99,
            binding==1
                ? "Нажми кнопку"
                : keyName(StellarConfig.keys[1]),
            binding==1
        );

        text(
            g,"Режим",
            x+110,y+93,MUTED
        );

        button(
            g,x+167,y+87,
            128,
            spearModeName(),
            true
        );

        if (StellarConfig.spearMode==1) {
            text(
                g,
                "Удержание: "
                    +(StellarConfig.spearHold*50)
                    +" мс",
                x+110,y+116,
                WHITE
            );

            bar(
                g,x+111,y+130,
                181,
                (StellarConfig.spearHold-3)/57.0,
                ui(0)
            );

            rounded(
                g,x+109,y+146,
                186,28,5,
                alpha(ui(0),20)
            );

            text(
                g,
                "Использует копьё, затем",
                x+115,y+151,
                WHITE
            );

            text(
                g,
                "оставляет булаву в руке",
                x+115,y+163,
                ui(0)
            );

        } else {
            text(
                g,
                "Задержка: "
                    +(StellarConfig.delay[1]*50)
                    +" мс",
                x+110,y+116,WHITE
            );

            bar(
                g,x+111,y+130,
                181,
                (StellarConfig.delay[1]-1)/9.0,
                ui(0)
            );

            text(
                g,"Вернуть предмет",
                x+110,y+146,WHITE
            );

            toggle(
                g,x+273,y+144,
                StellarConfig.restore[1] ? 1 : 0,
                ui(0)
            );

            text(
                g,"Ждать восстановления",
                x+110,y+166,WHITE
            );

            toggle(
                g,x+273,y+164,
                StellarConfig.spearReady ? 1 : 0,
                ui(0)
            );
        }

        text(
            g,"Нужные предметы - в хотбаре",
            x+110,y+195,
            MUTED
        );
    }

    private void clickSpear(
        double mx,double my,
        int x,int y
    ) {
        if (hit(
            mx,my,x+250,y+42,45,19
        )) {
            selected=-1;
            return;
        }

        if (hit(
            mx,my,x+196,y+63,99,19
        )) {
            binding=1;
            return;
        }

        if (hit(
            mx,my,x+167,y+87,128,19
        )) {
            StellarConfig.spearMode=
                (StellarConfig.spearMode+1)%3;

            return;
        }

        if (hit(
            mx,my,x+106,y+124,191,16
        )) {
            if (StellarConfig.spearMode==1) {
                StellarConfig.spearHold=slider(
                    mx,x+111,3,60
                );
            } else {
                StellarConfig.delay[1]=slider(
                    mx,x+111,1,10
                );
            }
        }

        if (StellarConfig.spearMode!=1) {
            if (hit(
                mx,my,x+106,y+140,190,19
            )) {
                StellarConfig.restore[1]=
                    !StellarConfig.restore[1];
            }

            if (hit(
                mx,my,x+106,y+160,190,19
            )) {
                StellarConfig.spearReady=
                    !StellarConfig.spearReady;
            }
        }
    }
''')

e_save("StellarScreen.java", stellar)

# ============================================================
# NEW MAIN MENU
# ============================================================

screen = e_read("NovaScreen.java")

screen = e_replace(
    screen,
    "private static final int W=314;",
    r'''
    private static final int W=314;

    private boolean dashboard() {
        return selected<0 &&
            editor<0 &&
            category>=0 &&
            category<7;
    }

    private int dashboardWidth() {
        return Math.max(
            314,
            Math.min(430,width-16)
        );
    }

    private int dashboardHeight() {
        return Math.max(
            226,
            Math.min(286,height-12)
        );
    }

    private int dashLeft() {
        return (width-dashboardWidth())/2;
    }

    private int dashTop() {
        int offset=0;

        if (animations) {
            double progress=Math.min(
                1,
                (System.currentTimeMillis()-opened)
                    /230.0
            );

            offset=(int)(
                10*Math.pow(1-progress,3)
            );
        }

        return (height-dashboardHeight())/2+offset;
    }
''',
    "dashboard dimensions"
)

screen = e_replace(
    screen,
    "int accent=ui(0);",
    r'''
        int accent=ui(0);

        if (dashboard()) {
            drawDashboard(
                g,mx,my,ease
            );
            return;
        }
''',
    "new main dashboard"
)

screen = e_replace(
    screen,
    "int mb=event.button();",
    r'''
        int mb=event.button();

        if (dashboard()) {
            return clickDashboard(
                mx,my,mb
            );
        }
''',
    "new dashboard click"
)

screen = screen.replace(
    '"STELLAR"',
    '"ECLIPSE"'
)

screen = screen.replace(
    '"STELLAR  /  Правый Shift"',
    '"ECLIPSE  /  Правый Shift"'
)

screen = screen.replace(
    '0x080912',
    '0x090A0F'
)

screen = e_append(screen, r'''

    // ========================================================
    // ECLIPSE DESCRIPTIONS
    // ========================================================

    private static final String[] DESCRIPTIONS={
        "Эффекты при атаке",
        "Здоровье противника",
        "Реакция на урон",
        "Кольцо вокруг цели",
        "Эффект критического удара",

        "Волны под ногами",
        "Световая лента",
        "Эффект касания земли",
        "Частицы движения",
        "Следы на поверхности",
        "Двойная спираль",

        "Эффект гибели",
        "Восстановление HP",
        "Предупреждение об HP",
        "Энергия вокруг игрока",

        "Внешний вид прицела",
        "Подсветка границ",
        "Центральная точка",
        "Огни вокруг игрока",

        "Ночные частицы",
        "Декоративный снег",
        "Магические искры",
        "Дымка у поверхности",

        "Кольцо над головой",
        "Модели крыльев",
        "Корона, шляпа, рога",
        "Орбита кристаллов",
        "Гранёное сердце",
        "Кристальная спираль",

        "NOVA, FPS и пинг",
        "Активные функции",
        "Нажатые клавиши",
        "Положение в мире",
        "Прочность предметов",
        "Активные эффекты",
        "Скорость движения",
        "Текущее время",
        "Панель здоровья"
    };

    private void drawDashboard(
        GuiGraphics g,
        int mx,int my,
        float ease
    ) {
        int x=dashLeft();
        int y=dashTop();

        int w=dashboardWidth();
        int h=dashboardHeight();

        int accent=ui(0);

        NovaWallpaper.draw(
            g,width,height
        );

        if (shadows) {
            rounded(
                g,x-5,y+4,
                w+10,h+6,
                15,0x35000000
            );

            rounded(
                g,x-2,y+2,
                w+4,h+4,
                13,0x55000000
            );
        }

        rounded(
            g,x-1,y-1,
            w+2,h+2,
            12,alpha(accent,80)
        );

        rounded(
            g,x,y,w,h,
            11,
            alpha(
                0x090A10,
                Math.min(
                    255,
                    160+opacity*95/100
                )
            )
        );

        int sidebar=101;

        rounded(
            g,x+5,y+5,
            sidebar-7,h-10,
            9,0xEA101119
        );

        g.fill(
            x+sidebar,y+16,
            x+sidebar+1,y+h-16,
            0x22FFFFFF
        );

        // Brand

        if (shadows) {
            glow(
                g,x+13,y+12,
                22,22,accent
            );
        }

        rounded(
            g,x+13,y+12,
            22,22,6,
            alpha(accent,32)
        );

        logo(
            g,x+24,y+23,
            accent
        );

        text(
            g,"NOVA",
            x+41,y+13,
            WHITE
        );

        text(
            g,"ECLIPSE",
            x+41,y+25,
            accent
        );

        g.fill(
            x+14,y+40,
            x+88,y+41,
            0x24FFFFFF
        );

        int navStep=Math.max(
            14,
            Math.min(
                19,
                (h-65)/11
            )
        );

        // Navigation

        for (int i=0;i<11;i++) {
            int by=y+45+i*navStep;

            int bh=navStep-1;

            boolean active=i==category;

            boolean over=inside(
                mx,my,
                x+9,by,
                85,bh
            );

            if (active) {
                rounded(
                    g,x+9,by,
                    85,bh,5,
                    alpha(accent,33)
                );

                rounded(
                    g,x+9,by+3,
                    2,bh-6,
                    1,accent
                );

            } else if (over) {
                rounded(
                    g,x+9,by,
                    85,bh,5,
                    0x16FFFFFF
                );
            }

            int color=active
                ? accent
                : over ? WHITE : MUTED;

            int offset=(bh-9)/2;

            if (i<9) {
                celestialCategory(
                    g,x+16,by+offset,
                    i,color
                );
            } else {
                if (i==9) {
                    rounded(
                        g,x+15,by+offset,
                        10,8,2,color
                    );

                    rounded(
                        g,x+16,by+offset+1,
                        8,6,1,0xFF12131C
                    );

                    g.fill(
                        x+18,by+offset+4,
                        x+22,by+offset+5,
                        color
                    );
                } else {
                    rounded(
                        g,x+15,by+offset,
                        10,8,2,color
                    );

                    rounded(
                        g,x+16,by+offset+1,
                        8,6,1,0xFF12131C
                    );

                    g.fill(
                        x+18,by+offset+2,
                        x+20,by+offset+4,
                        color
                    );
                }
            }

            String name=i<9
                ? CATEGORIES[i]
                : i==9
                ? "Макросы"
                : "Обои";

            text(
                g,
                fit(name,63),
                x+29,by+offset+1,
                color
            );
        }

        text(
            g,
            "v"+VERSION,
            x+15,y+h-15,
            0xFF818298
        );

        // Content header

        int contentX=x+111;
        int contentW=w-122;

        int[] list=MODULES[category];

        int activeCount=0;

        for (int id:list) {
            if (enabled[id]) {
                activeCount++;
            }
        }

        text(
            g,
            CATEGORIES[category],
            contentX,y+16,
            WHITE
        );

        String counter=
            activeCount+" / "+list.length;

        int counterW=
            NovaRender.width(counter)+18;

        rounded(
            g,
            contentX+contentW-counterW,
            y+10,
            counterW,19,
            5,alpha(accent,23)
        );

        text(
            g,counter,
            contentX+contentW-counterW+9,
            y+16,
            accent
        );

        g.fill(
            contentX,y+35,
            contentX+contentW,
            y+36,
            0x22FFFFFF
        );

        rounded(
            g,contentX,y+34,
            36,2,1,
            accent
        );

        // Cards

        int gap=6;

        int cardW=(contentW-gap)/2;

        int rows=(list.length+1)/2;

        int available=h-69;

        int cardH=Math.min(
            48,
            (available-(rows-1)*gap)
                /Math.max(1,rows)
        );

        for (int i=0;i<list.length;i++) {
            int id=list[i];

            int bx=contentX+
                (i%2)*(cardW+gap);

            int by=y+45+
                (i/2)*(cardH+gap);

            boolean over=inside(
                mx,my,
                bx,by,
                cardW,cardH
            );

            toggles[id]+=(
                (enabled[id] ? 1 : 0)
                -toggles[id]
            )*ease;

            hover[id]+=(
                (over ? 1 : 0)
                -hover[id]
            )*ease;

            int moduleColor=fx(id,0);

            int border=enabled[id]
                ? alpha(
                    accent,
                    72+(int)(hover[id]*70)
                )
                : alpha(
                    0x88899E,
                    28+(int)(hover[id]*65)
                );

            rounded(
                g,bx,by,
                cardW,cardH,
                7,border
            );

            int shade=
                18+(int)(hover[id]*11);

            int bg=
                0xFF000000
                |(shade<<16)
                |((shade+1)<<8)
                |(shade+9);

            rounded(
                g,bx+1,by+1,
                cardW-2,cardH-2,
                6,bg
            );

            if (enabled[id]) {
                rounded(
                    g,bx+1,by+1,
                    cardW-2,cardH-2,
                    6,alpha(accent,13)
                );

                rounded(
                    g,bx+2,by+7,
                    2,cardH-14,
                    1,accent
                );
            }

            if (cardH>=39) {
                text(
                    g,
                    fit(
                        NAMES[id],
                        cardW-17
                    ),
                    bx+8,by+6,
                    enabled[id]
                        ? WHITE
                        : 0xFFC1C2D0
                );

                text(
                    g,
                    fit(
                        DESCRIPTIONS[id],
                        cardW-17
                    ),
                    bx+8,by+17,
                    0xFF9293A5
                );

                rounded(
                    g,bx+8,
                    by+cardH-12,
                    6,6,3,
                    moduleColor
                );

                text(
                    g,
                    enabled[id]
                        ? "Вкл"
                        : "Выкл",
                    bx+19,
                    by+cardH-13,
                    enabled[id]
                        ? accent
                        : MUTED
                );

                toggle(
                    g,
                    bx+cardW-27,
                    by+cardH-15,
                    toggles[id],
                    accent
                );

            } else {
                text(
                    g,
                    fit(
                        NAMES[id],
                        cardW-15
                    ),
                    bx+7,by+4,
                    enabled[id]
                        ? WHITE
                        : MUTED
                );

                rounded(
                    g,bx+8,
                    by+cardH-10,
                    5,5,2,
                    moduleColor
                );

                toggle(
                    g,
                    bx+cardW-26,
                    by+cardH-13,
                    toggles[id],
                    accent
                );
            }
        }

        // Footer

        g.fill(
            contentX,y+h-20,
            contentX+contentW,
            y+h-19,
            0x1EFFFFFF
        );

        String hint=
            "ЛКМ: включить  /  ПКМ: настройки";

        text(
            g,
            fit(hint,contentW),
            contentX,y+h-13,
            0xFF86879B
        );
    }

    private boolean clickDashboard(
        double mx,
        double my,
        int mb
    ) {
        int x=dashLeft();
        int y=dashTop();

        int w=dashboardWidth();
        int h=dashboardHeight();

        int navStep=Math.max(
            14,
            Math.min(
                19,
                (h-65)/11
            )
        );

        for (int i=0;i<11;i++) {
            int by=y+45+i*navStep;

            if (inside(
                mx,my,
                x+9,by,
                85,navStep-1
            )) {
                if (i==9 || i==10) {
                    if (minecraft!=null) {
                        minecraft.setScreen(
                            new StellarScreen(
                                this,
                                i==9 ? 0 : 1
                            )
                        );
                    }

                    return true;
                }

                category=i;
                rememberedCategory=i;

                selected=-1;
                editor=-1;

                return true;
            }
        }

        int[] list=MODULES[category];

        int contentX=x+111;
        int contentW=w-122;

        int gap=6;

        int cardW=(contentW-gap)/2;

        int rows=(list.length+1)/2;

        int available=h-69;

        int cardH=Math.min(
            48,
            (available-(rows-1)*gap)
                /Math.max(1,rows)
        );

        for (int i=0;i<list.length;i++) {
            int id=list[i];

            int bx=contentX+
                (i%2)*(cardW+gap);

            int by=y+45+
                (i/2)*(cardH+gap);

            if (inside(
                mx,my,
                bx,by,
                cardW,cardH
            )) {
                if (mb==0) {
                    enabled[id]=!enabled[id];

                    NovaHud.notify(
                        NAMES[id]+(
                            enabled[id]
                                ? " включено"
                                : " выключено"
                        )
                    );

                    NovaConfig.save();
                }

                if (mb==1) {
                    selected=id;
                    editor=-1;
                }

                if (mb==2) {
                    if (!custom[id]) {
                        colors[id+4]=
                            colors[group(id)];

                        rainbow[id+4]=
                            rainbow[group(id)];
                    }

                    custom[id]=true;
                    selected=id;
                    editor=id+4;

                    NovaConfig.save();
                }

                return true;
            }
        }

        return true;
    }
''')

e_save("NovaScreen.java", screen)

# ============================================================
# STARTUP MESSAGE
# ============================================================

client = e_read("NovaClient.java")

client = client.replace(
    "STELLAR 0.9.0",
    "ECLIPSE 0.9.5"
)

e_save("NovaClient.java", client)

# ============================================================
# VALIDATION
# ============================================================

required_files = [
    "NovaClient.java",
    "NovaConfig.java",
    "NovaHud.java",
    "NovaScreen.java",
    "NovaRender.java",
    "NovaWorldRenderer.java",
    "NovaSpear.java",
    "NovaMacros.java",
    "StellarConfig.java",
    "StellarScreen.java",
    "NovaWallpaper.java"
]

for name in required_files:
    source = e_read(name)

    if not source.strip():
        raise RuntimeError(
            "Empty Java file: " + name
        )

    if source.count("{") != source.count("}"):
        raise RuntimeError(
            "Unbalanced Java braces: " + name
        )

    print(
        "[ECLIPSE]",
        name,
        len(source.splitlines()),
        "lines"
    )

print("========================================")
print("NOVA VISUALS 0.9.5 ECLIPSE")
print("New dashboard interface")
print("Dedicated macro and wallpaper navigation")
print("Spear use controller")
print("Automatic mace selection")
print("Three spear modes")
print("Source generation complete")
print("Ready for Gradle compilation")
print("========================================")


# =====================================================================
# NOVA VISUALS 0.9.1 - SMOOTH 3D VISUALS & ANTI-PIXEL GLASS UI OVERWRITE
# =====================================================================
import os

_nova_src_dir = os.path.join("NOVA-Visuals", "src", "main", "java", "dev", "nova")
os.makedirs(_nova_src_dir, exist_ok=True)

# ---------------------------------------------------------------------
# 1. NovaRender.java - Гладкий рендерер без пиксельных рамок
# ---------------------------------------------------------------------
with open(os.path.join(_nova_src_dir, "NovaRender.java"), "w", encoding="utf-8") as f:
    f.write('''package dev.nova;

import net.minecraft.client.gui.GuiGraphics;

public class NovaRender {

    public static void drawGlassPanel(GuiGraphics g, int x, int y, int w, int h, int bgColor, int borderColor) {
        // Мягкая внешняя тень (убирает резкую пиксельную ступеньку)
        g.fill(x - 2, y - 2, x + w + 2, y + h + 2, 0x0A000000);
        g.fill(x - 1, y - 1, x + w + 1, y + h + 1, 0x18000000);

        // Основное матовое стекло
        g.fill(x, y, x + w, y + h, bgColor);

        // Мягкий верхний блик стекла
        int highlightH = Math.min(18, h / 2);
        g.fillGradient(x + 1, y + 1, x + w - 1, y + 1 + highlightH, 0x18FFFFFF, 0x00FFFFFF);

        // Тонкая аккуратная рамка
        g.fill(x, y, x + w, y + 1, borderColor);
        g.fill(x, y + h - 1, x + w, y + h, borderColor);
        g.fill(x, y + 1, x + 1, y + h - 1, borderColor);
        g.fill(x + w - 1, y + 1, x + w, y + h - 1, borderColor);
    }

    public static void drawCard(GuiGraphics g, int x, int y, int w, int h, boolean hovered) {
        int bg = hovered ? 0x991E1F2E : 0x77141521;
        int border = hovered ? 0x66C77DFF : 0x22FFFFFF;

        // Мягкая фоновая подложка
        g.fill(x - 1, y - 1, x + w + 1, y + h + 1, 0x12000000);
        g.fill(x, y, x + w, y + h, bg);

        if (hovered) {
            g.fillGradient(x + 1, y + 1, x + w - 1, y + 14, 0x15C77DFF, 0x00C77DFF);
        }

        // Грани карточки
        g.fill(x, y, x + w, y + 1, border);
        g.fill(x, y + h - 1, x + w, y + h, border);
        g.fill(x, y + 1, x + 1, y + h - 1, border);
        g.fill(x + w - 1, y + 1, x + w, y + h - 1, border);
    }

    public static void drawPillToggle(GuiGraphics g, int x, int y, int w, int h, boolean active, int accentColor) {
        int trackColor = active ? accentColor : 0xFF262838;
        int knobColor = 0xFFFFFFFF;

        // Корпус переключателя (сглаженная плашка)
        g.fill(x + 1, y, x + w - 1, y + h, trackColor);
        g.fill(x, y + 1, x + w, y + h - 1, trackColor);

        // Ползунок (круглый бегунок)
        int knobSize = h - 4;
        int knobX = active ? (x + w - knobSize - 2) : (x + 2);
        int knobY = y + 2;

        g.fill(knobX + 1, knobY, knobX + knobSize - 1, knobY + knobSize, knobColor);
        g.fill(knobX, knobY + 1, knobX + knobSize, knobY + knobSize - 1, knobColor);
    }

    public static void drawSmoothSlider(GuiGraphics g, int x, int y, int w, int h, float progress, int accentColor) {
        progress = Math.max(0f, Math.min(1f, progress));
        int trackH = 4;
        int trackY = y + (h - trackH) / 2;

        // Фоновая линия
        g.fill(x, trackY, x + w, trackY + trackH, 0xFF252738);

        // Заполненная часть с акцентом
        int fillW = (int) (w * progress);
        if (fillW > 0) {
            g.fill(x, trackY, x + fillW, trackY + trackH, accentColor);
        }

        // Ручка слайдера
        int thumbX = x + fillW - 2;
        int thumbY = trackY - 2;
        g.fill(thumbX, thumbY, thumbX + 5, thumbY + 8, 0xFFFFFFFF);
    }

    public static void drawPillBadge(GuiGraphics g, int x, int y, int w, int h, int bgColor, int borderColor) {
        g.fill(x + 1, y, x + w - 1, y + h, bgColor);
        g.fill(x, y + 1, x + w, y + h - 1, bgColor);

        g.fill(x + 1, y, x + w - 1, y + 1, borderColor);
        g.fill(x + 1, y + h - 1, x + w - 1, y + h, borderColor);
        g.fill(x, y + 1, x + 1, y + h - 1, borderColor);
        g.fill(x + w - 1, y + 1, x + w, y + h - 1, borderColor);
    }
}
''')

# ---------------------------------------------------------------------
# 2. NovaScreen.java - Полностью переработанное гладкое меню
# ---------------------------------------------------------------------
with open(os.path.join(_nova_src_dir, "NovaScreen.java"), "w", encoding="utf-8") as f:
    f.write('''package dev.nova;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

public class NovaScreen extends Screen {

    private int selectedTab = 0;
    private final String[] tabs = {"3D Модели", "Эффекты", "Интерфейс", "Настройки"};

    private int guiLeft;
    private int guiTop;
    private final int guiWidth = 470;
    private final int guiHeight = 290;

    private static class FeatureCard {
        String id;
        String title;
        String desc;
        int tab;
        boolean isSlider;
        float sliderVal;

        FeatureCard(String id, String title, String desc, int tab) {
            this(id, title, desc, tab, false, 0f);
        }

        FeatureCard(String id, String title, String desc, int tab, boolean isSlider, float sliderVal) {
            this.id = id;
            this.title = title;
            this.desc = desc;
            this.tab = tab;
            this.isSlider = isSlider;
            this.sliderVal = sliderVal;
        }

        boolean getState() {
            return switch (id) {
                case "wings" -> NovaConfig.wings;
                case "halo" -> NovaConfig.halo;
                case "crown" -> NovaConfig.crown;
                case "horns" -> NovaConfig.horns;
                case "orbit" -> NovaConfig.orbit;
                case "heart" -> NovaConfig.heart;
                case "galaxy" -> NovaConfig.galaxy;
                case "jumpCircles" -> NovaConfig.jumpCircles;
                case "trail" -> NovaConfig.trail;
                case "animations" -> NovaConfig.animations;
                case "hudEnabled" -> NovaConfig.hudEnabled;
                case "watermark" -> NovaConfig.watermark;
                case "speedometer" -> NovaConfig.speedometer;
                case "menuBlur" -> NovaConfig.menuBlur;
                default -> false;
            };
        }

        void toggle() {
            switch (id) {
                case "wings" -> NovaConfig.wings = !NovaConfig.wings;
                case "halo" -> NovaConfig.halo = !NovaConfig.halo;
                case "crown" -> NovaConfig.crown = !NovaConfig.crown;
                case "horns" -> NovaConfig.horns = !NovaConfig.horns;
                case "orbit" -> NovaConfig.orbit = !NovaConfig.orbit;
                case "heart" -> NovaConfig.heart = !NovaConfig.heart;
                case "galaxy" -> NovaConfig.galaxy = !NovaConfig.galaxy;
                case "jumpCircles" -> NovaConfig.jumpCircles = !NovaConfig.jumpCircles;
                case "trail" -> NovaConfig.trail = !NovaConfig.trail;
                case "animations" -> NovaConfig.animations = !NovaConfig.animations;
                case "hudEnabled" -> NovaConfig.hudEnabled = !NovaConfig.hudEnabled;
                case "watermark" -> NovaConfig.watermark = !NovaConfig.watermark;
                case "speedometer" -> NovaConfig.speedometer = !NovaConfig.speedometer;
                case "menuBlur" -> NovaConfig.menuBlur = !NovaConfig.menuBlur;
            }
        }
    }

    private final List<FeatureCard> cards = new ArrayList<>();

    public NovaScreen() {
        super(Component.literal("NOVA Visuals"));
        initCards();
    }

    private void initCards() {
        cards.clear();
        // Вкладка 0: 3D Модели
        cards.add(new FeatureCard("wings", "Крылья 3D", "Многосегментные анимированные крылья", 0));
        cards.add(new FeatureCard("halo", "Ореол 3D", "Гладкий парящий тороидальный нимб", 0));
        cards.add(new FeatureCard("crown", "Корона 3D", "Гранёная корона с сияющими кристаллами", 0));
        cards.add(new FeatureCard("horns", "Рога 3D", "Изогнутые полигональные рога", 0));
        cards.add(new FeatureCard("orbit", "Орбиты 3D", "Светящиеся сферы на орбитах вокруг тела", 0));
        cards.add(new FeatureCard("heart", "Сердце 3D", "Объёмное пульсирующее сердце над головой", 0));
        cards.add(new FeatureCard("galaxy", "Галактика 3D", "Двухрукавная спираль туманности вокруг пояса", 0));

        // Вкладка 1: Эффекты
        cards.add(new FeatureCard("jumpCircles", "Круги прыжка", "Гладкие двойные расширяющиеся кольца", 1));
        cards.add(new FeatureCard("trail", "Шлейф движения", "Плавная светящаяся лента за игроком", 1));
        cards.add(new FeatureCard("animations", "Динамика", "Сглаживание движений и покачивания", 1));

        // Вкладка 2: Интерфейс
        cards.add(new FeatureCard("hudEnabled", "Игровой HUD", "Информационные панели в реальном времени", 2));
        cards.add(new FeatureCard("watermark", "Ватермарк", "Минималистичный бейдж клиента", 2));
        cards.add(new FeatureCard("speedometer", "Спидометр", "Плавный датчик скорости перемещения", 2));

        // Вкладка 3: Настройки
        cards.add(new FeatureCard("menuBlur", "Глубина фона", "Мягкое затемнение игрового пространства", 3));
    }

    @Override
    protected void init() {
        super.init();
        guiLeft = (width - guiWidth) / 2;
        guiTop = (height - guiHeight) / 2;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // Мягкое фоновое затемнение вместо черной пиксельной заливки
        g.fill(0, 0, width, height, 0x8A06070D);

        int accent = NovaConfig.accentColor;

        // Основное окно - стекло с мягкими краями
        NovaRender.drawGlassPanel(g, guiLeft, guiTop, guiWidth, guiHeight, 0xE60D0E18, 0x33C77DFF);

        // Левая колонка навигации
        int navW = 120;
        g.fill(guiLeft, guiTop, guiLeft + navW, guiTop + guiHeight, 0x33000000);
        g.fill(guiLeft + navW - 1, guiTop, guiLeft + navW, guiTop + guiHeight, 0x1AFFFFFF);

        // Логотип без резких теней
        g.drawString(font, "NOVA", guiLeft + 16, guiTop + 16, accent, false);
        g.drawString(font, "VISUALS", guiLeft + 48, guiTop + 16, 0xFFFFFFFF, false);
        g.drawString(font, "v0.9.1 • STELLAR", guiLeft + 16, guiTop + 28, 0xFF6D708A, false);

        // Кнопки категорий
        int tabY = guiTop + 50;
        for (int i = 0; i < tabs.length; i++) {
            boolean active = (selectedTab == i);
            boolean hovered = mouseX >= guiLeft + 8 && mouseX <= guiLeft + navW - 8 && mouseY >= tabY && mouseY <= tabY + 24;

            if (active) {
                NovaRender.drawPillBadge(g, guiLeft + 8, tabY, navW - 16, 24, 0x2DC77DFF, 0x55C77DFF);
                // Акцентная полоска активности
                g.fill(guiLeft + 10, tabY + 4, guiLeft + 12, tabY + 20, accent);
            } else if (hovered) {
                NovaRender.drawPillBadge(g, guiLeft + 8, tabY, navW - 16, 24, 0x1AFFFFFF, 0x22FFFFFF);
            }

            int textColor = active ? 0xFFFFFFFF : (hovered ? 0xFFD8D8E8 : 0xFF888B9E);
            g.drawString(font, tabs[i], guiLeft + 18, tabY + 8, textColor, false);

            tabY += 28;
        }

        // Правая рабочая область
        int contentX = guiLeft + navW + 14;
        int contentY = guiTop + 16;
        int contentW = guiWidth - navW - 28;

        // Заголовок активного раздела
        g.drawString(font, tabs[selectedTab].toUpperCase(), contentX, contentY, 0xFFFFFFFF, false);
        g.drawString(font, "Настройка и персонализация визуальных модулей", contentX, contentY + 12, 0xFF72758E, false);

        // Сетка карточек (2 колонки)
        int cardStartY = contentY + 30;
        int cardW = (contentW - 10) / 2;
        int cardH = 46;

        int col = 0;
        int row = 0;

        for (FeatureCard card : cards) {
            if (card.tab != selectedTab) continue;

            int cx = contentX + col * (cardW + 10);
            int cy = cardStartY + row * (cardH + 8);

            boolean hovered = mouseX >= cx && mouseX <= cx + cardW && mouseY >= cy && mouseY <= cy + cardH;
            NovaRender.drawCard(g, cx, cy, cardW, cardH, hovered);

            // Название карточки
            g.drawString(font, card.title, cx + 10, cy + 8, 0xFFFFFFFF, false);

            // Описание карточки аккуратным мягким цветом
            String desc = card.desc;
            if (font.width(desc) > cardW - 46) {
                desc = font.plainSubstrByWidth(desc, cardW - 52) + "...";
            }
            g.drawString(font, desc, cx + 10, cy + 22, 0xFF8A8C9E, false);

            // Плавный бегунок включения
            NovaRender.drawPillToggle(g, cx + cardW - 32, cy + 8, 22, 12, card.getState(), accent);

            col++;
            if (col >= 2) {
                col = 0;
                row++;
            }
        }

        super.render(g, mouseX, mouseY, partialTick);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) {
            // Клик по табам слева
            int navW = 120;
            int tabY = guiTop + 50;
            for (int i = 0; i < tabs.length; i++) {
                if (mouseX >= guiLeft + 8 && mouseX <= guiLeft + navW - 8 && mouseY >= tabY && mouseY <= tabY + 24) {
                    selectedTab = i;
                    return true;
                }
                tabY += 28;
            }

            // Клик по карточкам
            int contentX = guiLeft + navW + 14;
            int contentW = guiWidth - navW - 28;
            int cardStartY = guiTop + 46 + 12;
            int cardW = (contentW - 10) / 2;
            int cardH = 46;

            int col = 0;
            int row = 0;

            for (FeatureCard card : cards) {
                if (card.tab != selectedTab) continue;

                int cx = contentX + col * (cardW + 10);
                int cy = cardStartY + row * (cardH + 8);

                if (mouseX >= cx && mouseX <= cx + cardW && mouseY >= cy && mouseY <= cy + cardH) {
                    card.toggle();
                    return true;
                }

                col++;
                if (col >= 2) {
                    col = 0;
                    row++;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == GLFW.GLFW_KEY_ESCAPE || keyCode == GLFW.GLFW_KEY_RIGHT_SHIFT) {
            this.onClose();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
''')

# ---------------------------------------------------------------------
# 3. NovaWorldRenderer.java - Гладкие кольца и чистая 3D геометрия
# ---------------------------------------------------------------------
with open(os.path.join(_nova_src_dir, "NovaWorldRenderer.java"), "w", encoding="utf-8") as f:
    f.write('''package dev.nova;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

public class NovaWorldRenderer {

    public static class JumpCircle {
        public final Vec3 pos;
        public final long spawnTime;
        public final float maxRadius = 2.4f;

        public JumpCircle(Vec3 pos) {
            this.pos = pos;
            this.spawnTime = System.currentTimeMillis();
        }

        public float getProgress() {
            long elapsed = System.currentTimeMillis() - spawnTime;
            return Math.min(1.0f, elapsed / 850.0f);
        }
    }

    public static final List<JumpCircle> circles = new ArrayList<>();
    private static boolean wasOnGround = true;

    public static void addJumpCircle(Vec3 pos) {
        if (circles.size() > 16) {
            circles.remove(0);
        }
        circles.add(new JumpCircle(pos));
    }

    public static void render(WorldRenderContext context) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;

        // Отслеживание прыжка для создания колец
        boolean onGround = mc.player.onGround();
        if (wasOnGround && !onGround && mc.player.getDeltaMovement().y > 0.05) {
            if (NovaConfig.jumpCircles) {
                addJumpCircle(mc.player.position());
            }
        }
        wasOnGround = onGround;

        Vec3 camPos = context.camera().getPosition();
        PoseStack poseStack = context.matrixStack();
        float partialTick = context.tickDelta();

        poseStack.pushPose();
        poseStack.translate(-camPos.x, -camPos.y, -camPos.z);
        Matrix4f pose = poseStack.last().pose();

        // 1. Отрисовка гладких двойных колец
        if (NovaConfig.jumpCircles && !circles.isEmpty()) {
            renderSmoothCircles(pose);
        }

        // 2. Отрисовка 3D моделей (крылья, ореол, корона, рога, орбиты)
        renderCosmetics3D(poseStack, pose, mc.player, partialTick);

        poseStack.popPose();
    }

    private static void renderSmoothCircles(Matrix4f pose) {
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableCull();
        RenderSystem.depthMask(false); // Исключает клиппинг и черные артефакты при наложении
        RenderSystem.setShader(GameRenderer::getPositionColorShader);

        Tesselator tesselator = Tesselator.getInstance();
        BufferBuilder buffer = tesselator.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);

        int accent = NovaConfig.accentColor;
        int cr = (accent >> 16) & 0xFF;
        int cg = (accent >> 8) & 0xFF;
        int cb = accent & 0xFF;

        int segments = 64; // Высокая детализация - чистый круг без изломов

        Iterator<JumpCircle> it = circles.iterator();
        while (it.hasNext()) {
            JumpCircle c = it.next();
            float p = c.getProgress();
            if (p >= 1.0f) {
                it.remove();
                continue;
            }

            float fade = 1.0f - p;
            float ease = (float) Math.sin(p * Math.PI * 0.5);

            // Кольцо 1 (Основная светящаяся волна)
            float r1 = ease * c.maxRadius;
            float w1 = 0.22f * fade;
            int alpha1 = (int) (180 * fade);

            drawConcentricRing(buffer, pose, c.pos.x, c.pos.y + 0.02, c.pos.z, r1, w1, cr, cg, cb, alpha1, segments);

            // Кольцо 2 (Вторичное внутреннее концентрическое кольцо)
            float r2 = ease * (c.maxRadius * 0.65f);
            float w2 = 0.14f * fade;
            int alpha2 = (int) (120 * fade);

            drawConcentricRing(buffer, pose, c.pos.x, c.pos.y + 0.025, c.pos.z, r2, w2, cr + 20, cg + 10, cb + 30, alpha2, segments);
        }

        MeshData mesh = buffer.build();
        if (mesh != null) {
            BufferUploader.drawWithShader(mesh);
        }

        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
    }

    private static void drawConcentricRing(BufferBuilder buf, Matrix4f pose, double x, double y, double z,
                                           float radius, float width, int r, int g, int b, int alpha, int segments) {
        if (radius <= 0.01f || alpha <= 0) return;

        float innerR = Math.max(0.01f, radius - width * 0.5f);
        float outerR = radius + width * 0.5f;

        r = Math.min(255, Math.max(0, r));
        g = Math.min(255, Math.max(0, g));
        b = Math.min(255, Math.max(0, b));

        for (int i = 0; i < segments; i++) {
            double a1 = (i * 2.0 * Math.PI) / segments;
            double a2 = ((i + 1) * 2.0 * Math.PI) / segments;

            float cos1 = (float) Math.cos(a1);
            float sin1 = (float) Math.sin(a1);
            float cos2 = (float) Math.cos(a2);
            float sin2 = (float) Math.sin(a2);

            // Квадрат ленты с мягким альфа-сходом к краям
            buf.addVertex(pose, (float) (x + cos1 * innerR), (float) y, (float) (z + sin1 * innerR)).setColor(r, g, b, alpha);
            buf.addVertex(pose, (float) (x + cos2 * innerR), (float) y, (float) (z + sin2 * innerR)).setColor(r, g, b, alpha);
            buf.addVertex(pose, (float) (x + cos2 * outerR), (float) y, (float) (z + sin2 * outerR)).setColor(r, g, b, 0);
            buf.addVertex(pose, (float) (x + cos1 * outerR), (float) y, (float) (z + sin1 * outerR)).setColor(r, g, b, 0);
        }
    }

    private static void renderCosmetics3D(PoseStack poseStack, Matrix4f pose, AbstractClientPlayer player, float partialTick) {
        Vec3 pos = player.getPosition(partialTick);
        float bodyYaw = Mth.rotLerp(partialTick, player.yBodyRotO, player.yBodyRot);
        float age = player.tickCount + partialTick;

        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableCull();
        RenderSystem.depthMask(false);
        RenderSystem.setShader(GameRenderer::getPositionColorShader);

        Tesselator tesselator = Tesselator.getInstance();
        BufferBuilder buf = tesselator.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);

        // 1. Сегментированные 3D крылья (чистая векторная геометрия без пыли)
        if (NovaConfig.wings) {
            renderSegmentedWings(buf, pose, pos, bodyYaw, age, player);
        }

        // 2. Гладкий 3D Ореол над головой
        if (NovaConfig.halo) {
            renderSmoothHalo(buf, pose, pos, age);
        }

        // 3. Гранёная 3D Корона
        if (NovaConfig.crown) {
            render3DCrown(buf, pose, pos, age);
        }

        // 4. Изогнутые 3D Рога
        if (NovaConfig.horns) {
            render3DHorns(buf, pose, pos, bodyYaw);
        }

        // 5. Орбитальные светящиеся сферы
        if (NovaConfig.orbit) {
            renderOrbitSpheres(buf, pose, pos, age);
        }

        // 6. Пульсирующее 3D Сердце
        if (NovaConfig.heart) {
            render3DHeart(buf, pose, pos, age);
        }

        // 7. Спиральная 3D Галактика
        if (NovaConfig.galaxy) {
            render3DGalaxy(buf, pose, pos, age);
        }

        MeshData mesh = buf.build();
        if (mesh != null) {
            BufferUploader.drawWithShader(mesh);
        }

        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
    }

    private static void renderSegmentedWings(BufferBuilder buf, Matrix4f pose, Vec3 p, float bodyYaw, float age, AbstractClientPlayer player) {
        float rad = (float) Math.toRadians(-bodyYaw);
        float cos = (float) Math.cos(rad);
        float sin = (float) Math.sin(rad);

        // Позиция крепления крыльев на спине
        double backX = p.x - sin * 0.16;
        double backY = p.y + 1.15;
        double backZ = p.z - cos * 0.16;

        // Динамический взмах
        boolean isMoving = player.getDeltaMovement().horizontalDistanceSqr() > 0.001;
        float flapSpeed = isMoving ? 0.28f : 0.12f;
        float flapRange = isMoving ? 28.0f : 14.0f;
        float flap = (float) Math.sin(age * flapSpeed) * flapRange;

        // Левое и правое крыло из 5 сегментов перьев
        renderSingleWing(buf, pose, backX, backY, backZ, cos, sin, flap, 1.0f);
        renderSingleWing(buf, pose, backX, backY, backZ, cos, sin, -flap, -1.0f);
    }

    private static void renderSingleWing(BufferBuilder buf, Matrix4f pose, double bx, double by, double bz,
                                         float cos, float sin, float flap, float side) {
        int rBase = 240, gBase = 220, bBase = 255; // Бело-лавандовая основа
        int rTip = 199, gTip = 125, bTip = 255;    // Розово-аметистовые концы

        float wingAngle = (float) Math.toRadians(side * (45.0f + flap));
        float spanX = (float) Math.cos(wingAngle) * side;
        float spanZ = (float) Math.sin(wingAngle);

        for (int i = 0; i < 4; i++) {
            float length = 0.55f + i * 0.22f;
            float drop = -0.12f * i;

            float x1 = (float) bx;
            float y1 = (float) by + 0.15f - (i * 0.06f);
            float z1 = (float) bz;

            float x2 = (float) (bx + (cos * spanX - sin * spanZ) * length);
            float y2 = (float) (by + 0.35f + drop);
            float z2 = (float) (bz + (sin * spanX + cos * spanZ) * length);

            buf.addVertex(pose, x1, y1, z1).setColor(rBase, gBase, bBase, 220);
            buf.addVertex(pose, x1, y1 - 0.12f, z1).setColor(rBase, gBase, bBase, 180);
            buf.addVertex(pose, x2, y2 - 0.18f, z2).setColor(rTip, gTip, bTip, 140);
            buf.addVertex(pose, x2, y2, z2).setColor(rTip, gTip, bTip, 220);
        }
    }

    private static void renderSmoothHalo(BufferBuilder buf, Matrix4f pose, Vec3 p, float age) {
        double hx = p.x;
        double hy = p.y + 2.15 + Math.sin(age * 0.08) * 0.04;
        double hz = p.z;

        float radius = 0.36f;
        float width = 0.06f;
        int segments = 40;

        for (int i = 0; i < segments; i++) {
            double a1 = (i * 2.0 * Math.PI) / segments;
            double a2 = ((i + 1) * 2.0 * Math.PI) / segments;

            float cos1 = (float) Math.cos(a1);
            float sin1 = (float) Math.sin(a1);
            float cos2 = (float) Math.cos(a2);
            float sin2 = (float) Math.sin(a2);

            buf.addVertex(pose, (float) (hx + cos1 * (radius - width)), (float) hy, (float) (hz + sin1 * (radius - width))).setColor(255, 255, 255, 230);
            buf.addVertex(pose, (float) (hx + cos2 * (radius - width)), (float) hy, (float) (hz + sin2 * (radius - width))).setColor(255, 255, 255, 230);
            buf.addVertex(pose, (float) (hx + cos2 * (radius + width)), (float) hy, (float) (hz + sin2 * (radius + width))).setColor(199, 125, 255, 0);
            buf.addVertex(pose, (float) (hx + cos1 * (radius + width)), (float) hy, (float) (hz + sin1 * (radius + width))).setColor(199, 125, 255, 0);
        }
    }

    private static void render3DCrown(BufferBuilder buf, Matrix4f pose, Vec3 p, float age) {
        double cx = p.x;
        double cy = p.y + 2.05 + Math.sin(age * 0.06) * 0.02;
        double cz = p.z;

        int peaks = 5;
        float r = 0.28f;

        for (int i = 0; i < peaks; i++) {
            double a1 = (i * 2.0 * Math.PI) / peaks + (age * 0.02);
            double a2 = ((i + 1) * 2.0 * Math.PI) / peaks + (age * 0.02);
            double mid = (a1 + a2) * 0.5;

            float x1 = (float) (cx + Math.cos(a1) * r);
            float z1 = (float) (cz + Math.sin(a1) * r);
            float x2 = (float) (cx + Math.cos(a2) * r);
            float z2 = (float) (cz + Math.sin(a2) * r);
            float xm = (float) (cx + Math.cos(mid) * (r + 0.04f));
            float zm = (float) (cz + Math.sin(mid) * (r + 0.04f));

            // Зубец короны
            buf.addVertex(pose, x1, (float) cy, z1).setColor(255, 215, 0, 220);
            buf.addVertex(pose, x2, (float) cy, z2).setColor(255, 215, 0, 220);
            buf.addVertex(pose, xm, (float) cy + 0.16f, zm).setColor(255, 120, 200, 255);
            buf.addVertex(pose, xm, (float) cy + 0.16f, zm).setColor(255, 120, 200, 255);
        }
    }

    private static void render3DHorns(BufferBuilder buf, Matrix4f pose, Vec3 p, float bodyYaw) {
        float rad = (float) Math.toRadians(-bodyYaw);
        float cos = (float) Math.cos(rad);
        float sin = (float) Math.sin(rad);

        double hx = p.x;
        double hy = p.y + 1.95;
        double hz = p.z;

        renderHornSide(buf, pose, hx, hy, hz, cos, sin, 1.0f);
        renderHornSide(buf, pose, hx, hy, hz, cos, sin, -1.0f);
    }

    private static void renderHornSide(BufferBuilder buf, Matrix4f pose, double x, double y, double z, float cos, float sin, float side) {
        float offsetSide = side * 0.16f;
        float baseOffsetX = cos * offsetSide;
        float baseOffsetZ = sin * offsetSide;

        float x1 = (float) (x + baseOffsetX);
        float y1 = (float) y;
        float z1 = (float) (z + baseOffsetZ);

        float x2 = (float) (x + baseOffsetX * 1.8 - sin * 0.18);
        float y2 = (float) (y + 0.28);
        float z2 = (float) (z + baseOffsetZ * 1.8 - cos * 0.18);

        buf.addVertex(pose, x1, y1, z1).setColor(140, 60, 220, 230);
        buf.addVertex(pose, x1, y1 + 0.05f, z1).setColor(140, 60, 220, 230);
        buf.addVertex(pose, x2, y2 + 0.05f, z2).setColor(255, 120, 220, 255);
        buf.addVertex(pose, x2, y2, z2).setColor(255, 120, 220, 255);
    }

    private static void renderOrbitSpheres(BufferBuilder buf, Matrix4f pose, Vec3 p, float age) {
        for (int i = 0; i < 3; i++) {
            double angle = (age * 0.05) + (i * (Math.PI * 2.0 / 3.0));
            double ox = p.x + Math.cos(angle) * 0.85;
            double oy = p.y + 1.1 + Math.sin(age * 0.08 + i) * 0.2;
            double oz = p.z + Math.sin(angle) * 0.85;

            float sz = 0.06f;
            buf.addVertex(pose, (float) (ox - sz), (float) (oy - sz), (float) oz).setColor(220, 160, 255, 240);
            buf.addVertex(pose, (float) (ox + sz), (float) (oy - sz), (float) oz).setColor(220, 160, 255, 240);
            buf.addVertex(pose, (float) (ox + sz), (float) (oy + sz), (float) oz).setColor(255, 255, 255, 255);
            buf.addVertex(pose, (float) (ox - sz), (float) (oy + sz), (float) oz).setColor(255, 255, 255, 255);
        }
    }

    private static void render3DHeart(BufferBuilder buf, Matrix4f pose, Vec3 p, float age) {
        double hx = p.x;
        double hy = p.y + 2.15;
        double hz = p.z;

        float beat = 1.0f + (float) Math.pow(Math.sin(age * 0.15), 4) * 0.18f;
        float sz = 0.08f * beat;

        buf.addVertex(pose, (float) hx, (float) (hy - sz * 1.4), (float) hz).setColor(255, 60, 120, 240);
        buf.addVertex(pose, (float) (hx + sz * 1.2), (float) hy, (float) hz).setColor(255, 120, 180, 240);
        buf.addVertex(pose, (float) hx, (float) (hy + sz), (float) hz).setColor(255, 180, 220, 255);
        buf.addVertex(pose, (float) (hx - sz * 1.2), (float) hy, (float) hz).setColor(255, 120, 180, 240);
    }

    private static void render3DGalaxy(BufferBuilder buf, Matrix4f pose, Vec3 p, float age) {
        double gx = p.x;
        double gy = p.y + 0.9;
        double gz = p.z;

        int arms = 2;
        int points = 24;

        for (int a = 0; a < arms; a++) {
            double armOffset = a * Math.PI;
            for (int i = 0; i < points; i++) {
                double t = (i / (double) points) * 2.2;
                double angle = t * 2.5 + (age * 0.04) + armOffset;
                double r = 0.2 + t * 0.35;

                float px = (float) (gx + Math.cos(angle) * r);
                float pz = (float) (gz + Math.sin(angle) * r);
                float py = (float) (gy + Math.sin(angle * 2.0) * 0.04);

                float sz = 0.025f;
                buf.addVertex(pose, px - sz, py, pz).setColor(180, 120, 255, 180);
                buf.addVertex(pose, px + sz, py, pz).setColor(180, 120, 255, 180);
                buf.addVertex(pose, px + sz, py + sz, pz).setColor(255, 140, 220, 220);
                buf.addVertex(pose, px - sz, py + sz, pz).setColor(255, 140, 220, 220);
            }
        }
    }
}
''')
print("[NOVA 0.9.1] Smooth 3D Visuals and Anti-Pixel Glass UI patch successfully applied.")
