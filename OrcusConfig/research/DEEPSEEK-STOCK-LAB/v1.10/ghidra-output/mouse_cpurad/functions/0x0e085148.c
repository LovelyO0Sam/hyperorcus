
bool thunk_FUN_0e07b2dc(undefined4 *param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar2 = DAT_0e07b30c;
  bVar1 = *(byte *)(param_1 + 1);
  iVar3 = (uint)bVar1 * 0x14;
  iVar4 = DAT_0e07b30c + iVar3;
  if ((*(int *)(DAT_0e07b30c + iVar3) == 0) && (iVar3 = FUN_0e0850f4(*param_1,2), iVar3 != 0)) {
    *(undefined1 *)(iVar4 + 8) = 1;
  }
  return *(char *)((uint)bVar1 * 0x14 + iVar2 + 8) != '\x02';
}

