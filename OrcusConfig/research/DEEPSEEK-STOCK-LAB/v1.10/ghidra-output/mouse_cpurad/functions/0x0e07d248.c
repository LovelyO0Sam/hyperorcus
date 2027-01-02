
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e07d248(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  uint uVar6;
  undefined8 uVar7;
  
  uVar7 = FUN_0e07d0bc(0);
  iVar2 = DAT_0e07d304;
  iVar5 = iRam0e07d300 + 0x800;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setMainStackPointer(iVar5);
  }
  setMainStackPointerLimit(iRam0e07d300);
  *(undefined1 *)(DAT_0e07d304 + 0x22) = 0xe0;
  *(undefined1 *)(iVar2 + 0x1f) = 0x40;
  *(undefined1 *)(iVar2 + 0x18) = 0;
  *(undefined1 *)(iVar2 + 0x19) = 0;
  *(undefined1 *)(iVar2 + 0x1a) = 0;
  *(undefined1 *)(iVar2 + 0x20) = 0;
  uVar3 = DAT_0e07d308;
  uVar6 = *(uint *)(iVar2 + 0x24) | 0x70000;
  *(uint *)(iVar2 + 0x24) = uVar6;
  *(undefined1 *)(iVar2 + 0x23) = 0;
  FUN_0e075644((int)uVar7,(int)((ulonglong)uVar7 >> 0x20),iVar5,uVar6,param_1,param_2,param_3,
               param_4);
  FUN_0e075980();
  *(undefined4 *)(iVar2 + 0x28) = 0xffffffff;
  *(undefined4 *)(iVar2 + 0x2c) = 0xffffffff;
  FUN_0e075cc8();
  FUN_0e0759f8();
  FUN_0e07dce0(DAT_0e07d30c);
  FUN_0e085408();
  FUN_0e075ff4();
  FUN_0e07d0bc(1);
  iVar2 = DAT_0e07d310;
  FUN_0e07d0bc(2);
  FUN_0e07e1e8();
  uVar4 = DAT_0e07d318;
  *(int *)(DAT_0e07d314 + 0x18) = iVar2;
  uVar4 = FUN_0e07dc08(iVar2,uVar4,0xe00,uVar3,0,0,0,0,1,DAT_0e07d31c);
  *(byte *)(iVar2 + 0xd) = *(byte *)(iVar2 + 0xd) & 0xfb;
  FUN_0e085ad2(iVar2);
  FUN_0e07d1cc(0);
  FUN_0e075940(iVar2,uVar4,uVar3);
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

