
void FUN_0e067ad0(void)

{
  int iVar1;
  code *pcVar2;
  int iVar3;
  
  thunk_FUN_0e075800(0x28);
  pcVar2 = DAT_0e067b50;
  iVar1 = DAT_0e067b4c;
  *(undefined4 *)(DAT_0e067b4c + 4) = 1;
  *(undefined4 *)(iVar1 + 0xc) = 1;
  *(undefined4 *)(iVar1 + 0x308) = 0xffffffff;
  (*pcVar2)();
  iVar3 = DAT_0e067b54;
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_0e067b54 + 0x184) = 0x100;
  thunk_FUN_0e075828(0x28,0,1);
  *(undefined4 *)(iVar1 + 0x508) = 0;
  *(undefined4 *)(iVar1 + 0x200) = 8;
  *(undefined4 *)(iVar1 + 0x304) = 0x480000;
  *(undefined4 *)(iVar1 + 0x510) = 5;
  *(undefined4 *)(iVar1 + 0x540) = 0;
  *(undefined4 *)(iVar1 + 0x544) = 0;
  *(undefined4 *)(iVar1 + 0x548) = 0;
  *(undefined4 *)(iVar1 + 0x54c) = 0;
  *(undefined4 *)(iVar1 + 0x550) = 0;
  *(undefined4 *)(iVar1 + 0x554) = 0;
  (*pcVar2)();
  *(undefined4 *)(iVar1 + 0xc) = 1;
  *(undefined4 *)(iVar1 + 4) = 1;
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(iVar3 + 0x184) = 0x100;
  return;
}

