
void FUN_0e03ebcc(uint param_1,uint param_2,undefined4 param_3,uint param_4,char param_5)

{
  int iVar1;
  uint extraout_r2;
  int iVar2;
  int iVar3;
  int *piVar4;
  uint local_18;
  uint local_14;
  
  iVar1 = (int)(short)param_1;
  iVar2 = *(byte *)(DAT_0e03ec38 + param_1 + 0x24) + 7;
  iVar3 = DAT_0e03ec38 + iVar2 * 8;
  *(undefined4 *)(DAT_0e03ec38 + iVar2 * 8) = param_3;
  *(uint *)(iVar3 + 4) = param_4;
  if (param_5 == '\0') {
    *(undefined4 *)(iVar1 * 0x10 + 0x5f99c520) = param_3;
    *(uint *)(iVar1 * 0x10 + 0x5f99c524) = param_4 & 0xfffff;
  }
  else {
    *(undefined4 *)(iVar1 * 0x10 + 0x5f99c520) = param_3;
    *(uint *)(iVar1 * 0x10 + 0x5f99c524) = param_4 & 0xfffff;
    piVar4 = (int *)(DAT_0e03ec3c + iVar1 * 4);
    if ((*piVar4 != 0) &&
       (local_18 = param_1, local_14 = param_2, FUN_0e03eaf8(&local_18),
       local_14 <= param_4 && (uint)(extraout_r2 <= local_18) <= local_14 - param_4)) {
      *piVar4 = 0;
    }
  }
  return;
}

