
void FUN_23002e5c(undefined4 param_1,undefined4 param_2)

{
  char *pcVar1;
  
  pcVar1 = DAT_23002e90;
  if (*DAT_23002e90 == '\0') {
    thunk_FUN_0e08864a(DAT_23002e94,0,0x40);
    thunk_FUN_0e0885fc(DAT_23002e94,param_1,param_2);
    *pcVar1 = '\x01';
    (*DAT_2300691c)(DAT_23002e98);
    return;
  }
  return;
}

