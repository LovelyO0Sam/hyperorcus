
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e07d210(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  uint uVar6;
  undefined8 uVar7;
  
  uVar7 = FUN_0e07d084(0);
  iVar2 = DAT_0e07d2cc;
  iVar5 = iRam0e07d2c8 + 0x800;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setMainStackPointer(iVar5);
  }
  setMainStackPointerLimit(iRam0e07d2c8);
  *(undefined1 *)(DAT_0e07d2cc + 0x22) = 0xe0;
  *(undefined1 *)(iVar2 + 0x1f) = 0x40;
  *(undefined1 *)(iVar2 + 0x18) = 0;
  *(undefined1 *)(iVar2 + 0x19) = 0;
  *(undefined1 *)(iVar2 + 0x1a) = 0;
  *(undefined1 *)(iVar2 + 0x20) = 0;
  uVar3 = DAT_0e07d2d0;
  uVar6 = *(uint *)(iVar2 + 0x24) | 0x70000;
  *(uint *)(iVar2 + 0x24) = uVar6;
  *(undefined1 *)(iVar2 + 0x23) = 0;
  FUN_0e07561c((int)uVar7,(int)((ulonglong)uVar7 >> 0x20),iVar5,uVar6,param_1,param_2,param_3,
               param_4);
  FUN_0e075958();
  *(undefined4 *)(iVar2 + 0x28) = 0xffffffff;
  *(undefined4 *)(iVar2 + 0x2c) = 0xffffffff;
  FUN_0e075ca0();
  FUN_0e0759d0();
  FUN_0e07dca8(DAT_0e07d2d4);
  FUN_0e08539c();
  FUN_0e075fcc();
  FUN_0e07d084(1);
  iVar2 = DAT_0e07d2d8;
  FUN_0e07d084(2);
  FUN_0e07e1b0();
  uVar4 = DAT_0e07d2e0;
  *(int *)(DAT_0e07d2dc + 0x18) = iVar2;
  uVar4 = FUN_0e07dbd0(iVar2,uVar4,0xe00,uVar3,0,0,0,0,1,DAT_0e07d2e4);
  *(byte *)(iVar2 + 0xd) = *(byte *)(iVar2 + 0xd) & 0xfb;
  FUN_0e085a66(iVar2);
  FUN_0e07d194(0);
  FUN_0e075918(iVar2,uVar4,uVar3);
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

