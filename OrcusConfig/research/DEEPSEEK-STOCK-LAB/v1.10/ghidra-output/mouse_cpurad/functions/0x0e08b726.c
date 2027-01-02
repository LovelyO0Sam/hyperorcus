
void FUN_0e08b726(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  uint uVar3;
  code *pcVar4;
  uint local_1c [4];
  
  *DAT_0e08b770 = param_3;
  iVar2 = DAT_0e08b778;
  uVar1 = DAT_0e08b774;
  do {
    do {
      do {
        thunk_FUN_0e07d4cc(uVar1,local_1c,0xffffffff,0xffffffff);
      } while (local_1c[0] < 100);
      uVar3 = local_1c[0] - 100 & 0xff;
      pcVar4 = *(code **)(uVar3 * 9 + iVar2 + 5);
    } while (pcVar4 == (code *)0x0);
    (*pcVar4)(uVar3 * 9 + iVar2 + 1);
  } while( true );
}

