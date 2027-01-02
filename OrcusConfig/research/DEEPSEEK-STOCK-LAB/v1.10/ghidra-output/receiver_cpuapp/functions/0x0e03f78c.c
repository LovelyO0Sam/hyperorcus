
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e03f78c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  uint uVar6;
  undefined8 uVar7;
  
  uVar7 = FUN_0e03f61c(0);
  uVar3 = DAT_0e03f848;
  iVar2 = DAT_0e03f844;
  iVar5 = iRam0e03f840 + 0x800;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setMainStackPointer(iVar5);
  }
  setMainStackPointerLimit(iRam0e03f840);
  *(undefined1 *)(DAT_0e03f844 + 0x22) = 0xe0;
  *(undefined1 *)(iVar2 + 0x1f) = 0;
  *(undefined1 *)(iVar2 + 0x18) = 0;
  *(undefined1 *)(iVar2 + 0x19) = 0;
  *(undefined1 *)(iVar2 + 0x1a) = 0;
  *(undefined1 *)(iVar2 + 0x20) = 0;
  uVar6 = *(uint *)(iVar2 + 0x24) | 0x70000;
  *(uint *)(iVar2 + 0x24) = uVar6;
  *(undefined1 *)(iVar2 + 0x23) = 0;
  FUN_0e03cd00((int)uVar7,(int)((ulonglong)uVar7 >> 0x20),iVar5,uVar6,param_1,param_2,param_3,
               param_4);
  FUN_0e03cfc0();
  *(undefined4 *)(iVar2 + 0x28) = 0xffffffff;
  *(undefined4 *)(iVar2 + 0x2c) = 0xffffffff;
  FUN_0e03d2e0();
  FUN_0e03d010();
  FUN_0e03ff88(DAT_0e03f84c);
  FUN_0e042a64();
  FUN_0e03d448();
  FUN_0e03f61c(1);
  iVar2 = DAT_0e03f850;
  FUN_0e03f61c(2);
  FUN_0e040488();
  uVar4 = DAT_0e03f858;
  *(int *)(DAT_0e03f854 + 0x14) = iVar2;
  uVar4 = FUN_0e03feb0(iVar2,uVar4,0xe00,uVar3,0,0,0,0,1,DAT_0e03f85c);
  *(byte *)(iVar2 + 0xd) = *(byte *)(iVar2 + 0xd) & 0xfb;
  FUN_0e042cd8(iVar2);
  FUN_0e03f724(0);
  FUN_0e03cf80(iVar2,uVar4,uVar3);
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

