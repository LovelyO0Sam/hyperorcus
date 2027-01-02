
undefined4 FUN_0e03c168(void)

{
  uint uVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  int local_1c;
  
  uVar1 = DAT_0e03c25c;
  *DAT_0e03c260 = DAT_0e03c25c;
  *DAT_0e03c264 = 0;
  if ((DAT_0e03c268 & uVar1) == 0x2fc00000) {
    local_1c = 6;
    iVar2 = FUN_0e03c080(&local_1c);
    uVar1 = DAT_0e03c26c;
    iVar2 = iVar2 + local_1c * 4;
    *(uint *)(iVar2 + 0x80) = *(uint *)(iVar2 + 0x80) & DAT_0e03c26c | 0x500;
    FUN_0e041262(3);
    local_1c = 3;
    iVar2 = FUN_0e03c080(&local_1c);
    iVar2 = iVar2 + local_1c * 4;
    *(uint *)(iVar2 + 0x80) = *(uint *)(iVar2 + 0x80) & uVar1 | 0x503;
    FUN_0e04127a(5);
    local_1c = 5;
    iVar2 = FUN_0e03c080(&local_1c);
    iVar2 = iVar2 + local_1c * 4;
    *(uint *)(iVar2 + 0x80) = *(uint *)(iVar2 + 0x80) & uVar1 | 0x503;
    FUN_0e041292(3);
    FUN_0e041292(5);
    iVar2 = DAT_0e03c270;
    *(undefined4 *)(DAT_0e03c270 + 0x610) = 0xffffffff;
    *(undefined4 *)(iVar2 + 0x554) = extraout_r1;
    *(undefined4 *)(iVar2 + 0x5c0) = 0xff;
    *(undefined4 *)(iVar2 + 0x608) = extraout_r1;
    *(undefined4 *)(iVar2 + 0x604) = 5;
    *(undefined4 *)(iVar2 + 0x600) = 3;
    *(undefined4 *)(iVar2 + 0x52c) = 2;
    *(undefined4 *)(iVar2 + 0x5ac) = 1;
    *(undefined4 *)(iVar2 + 0x5b0) = 2;
    *(undefined4 *)(iVar2 + 0x304) = 4;
    *(undefined4 *)(iVar2 + 0x500) = 7;
    FUN_0e03ced8(0x1a5,extraout_r1,0);
    FUN_0e03cebc(0x1a5);
    *DAT_0e03c274 = 1;
    uVar3 = FUN_0e03c128(1);
  }
  else {
    uVar3 = 0;
  }
  return uVar3;
}

