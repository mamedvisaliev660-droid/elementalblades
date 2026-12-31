package com.elementalblades.entity;

public enum Hero {
    //       демон, HP, скорость, урон, дальность способности, перезарядка, оружие, вторая рука, костюм
    TANJIRO(false, 60, 0.32, 3, 6, 80, "tanjiro_katana", null, "tanjiro"),
    NEZUKO(false, 50, 0.36, 7, 7, 60, null, null, "nezuko"),
    ZENITSU(false, 50, 0.34, 3, 14, 90, "zenitsu_blade", null, "zenitsu"),
    INOSUKE(false, 60, 0.34, 2, 5, 70, "inosuke_blade", "inosuke_blade", null),
    RENGOKU(false, 160, 0.32, 4, 14, 100, "flame_katana", null, null),
    GIYU(false, 140, 0.32, 4, 6, 90, "water_katana", null, null),
    MITSURI(false, 120, 0.35, 3, 7, 90, "love_katana", null, "mitsuri"),
    SHINOBU(false, 90, 0.42, 1, 8, 70, "shinobu_blade", null, null),
    MUZAN(true, 400, 0.33, 12, 10, 80, null, null, null),
    AKAZA(true, 220, 0.37, 11, 6, 70, null, null, null),
    DOUMA(true, 200, 0.30, 7, 7, 90, null, null, null),
    KOKUSHIBO(true, 260, 0.32, 3, 14, 80, "kokushibo_blade", null, null),
    RUI(true, 90, 0.30, 4, 12, 70, null, null, null),
    NAKIME(true, 100, 0.25, 1, 12, 100, "demon_biwa", null, null);

    public final boolean demon;
    public final int health;
    public final double speed;
    public final double damage;
    public final double range;
    public final int cooldown;
    public final String weapon;
    public final String offhand;
    public final String armorSet;

    Hero(boolean demon, int health, double speed, double damage, double range, int cooldown,
         String weapon, String offhand, String armorSet) {
        this.demon = demon;
        this.health = health;
        this.speed = speed;
        this.damage = damage;
        this.range = range;
        this.cooldown = cooldown;
        this.weapon = weapon;
        this.offhand = offhand;
        this.armorSet = armorSet;
    }

    public String id() {
        return name().toLowerCase(java.util.Locale.ROOT);
    }
}
