
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0bb1d8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  uint uVar6;
  undefined8 uVar7;
  
  uVar7 = FUN_0e0bb060(0);
  iVar2 = DAT_0e0bb294;
  iVar5 = iRam0e0bb290 + 0x800;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setMainStackPointer(iVar5);
  }
  setMainStackPointerLimit(iRam0e0bb290);
  *(undefined1 *)(DAT_0e0bb294 + 0x22) = 0xe0;
  *(undefined1 *)(iVar2 + 0x1f) = 0x40;
  *(undefined1 *)(iVar2 + 0x18) = 0;
  *(undefined1 *)(iVar2 + 0x19) = 0;
  *(undefined1 *)(iVar2 + 0x1a) = 0;
  *(undefined1 *)(iVar2 + 0x20) = 0;
  uVar3 = DAT_0e0bb298;
  uVar6 = *(uint *)(iVar2 + 0x24) | 0x70000;
  *(uint *)(iVar2 + 0x24) = uVar6;
  *(undefined1 *)(iVar2 + 0x23) = 0;
  FUN_0e0b5550((int)uVar7,(int)((ulonglong)uVar7 >> 0x20),iVar5,uVar6,param_1,param_2,param_3,
               param_4);
  FUN_0e0b5854();
  *(undefined4 *)(iVar2 + 0x28) = 0xffffffff;
  *(undefined4 *)(iVar2 + 0x2c) = 0xffffffff;
  FUN_0e0b5b74();
  FUN_0e0b58a4();
  FUN_0e0bbc38(DAT_0e0bb29c);
  FUN_0e0c1e20();
  FUN_0e0b5e78();
  FUN_0e0bb060(1);
  iVar2 = DAT_0e0bb2a0;
  FUN_0e0bb060(2);
  FUN_0e0bc140();
  uVar4 = DAT_0e0bb2a8;
  *(int *)(DAT_0e0bb2a4 + 0x14) = iVar2;
  uVar4 = FUN_0e0bbb60(iVar2,uVar4,0xe00,uVar3,0,0,0,0,1,DAT_0e0bb2ac);
  *(byte *)(iVar2 + 0xd) = *(byte *)(iVar2 + 0xd) & 0xfb;
  FUN_0e0c23e6(iVar2);
  FUN_0e0bb170(0);
  FUN_0e0b5814(iVar2,uVar4,uVar3);
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

